"""Place BearSSL curve tables in DRAM and verify the secure-cloud memory layout."""
import re
import subprocess
from pathlib import Path

IRAM_BASE = 0x40100000
IRAM_END = IRAM_BASE + 48 * 1024

def capacity(text_end):
    if not IRAM_BASE <= text_end < IRAM_END:
        raise ValueError('Unexpected ESP8266 IRAM layout')
    # mmu_sec_heap(): (_text_end + 32) rounded down to 8 bytes.
    # UMM reserves two 8-byte blocks for its heap boundary bookkeeping.
    heap_start = (text_end + 32) & ~7
    return max(0, IRAM_END - heap_start - 16)

def require_budget(text_end, rx):
    available = capacity(text_end)
    required = rx + 512  # Same feasibility threshold as the runtime WSS guard.
    if available < required:
        raise ValueError(f'WSS IRAM budget exceeded: at most {available} B free, need {required} B')
    return available, required

def register(env):
    defines = env.ParseFlags(env.get('BUILD_FLAGS', [])).get('CPPDEFINES', [])
    values = {d[0]: d[1] for d in defines if isinstance(d, (tuple, list))}
    names = {d if isinstance(d, str) else d[0] for d in defines}
    if 'PIO_FRAMEWORK_ARDUINO_MMU_CACHE16_IRAM48_SECHEAP_SHARED' not in names:
        return
    rx = int(values.get('OG_WSS_RX', 16384))
    script = str(Path(env.subst("$PROJECT_DIR")) / "wss_iram_budget.py")
    ld = '$BUILD_DIR/ld/local.eagle.app.v6.common.ld'
    # With a 16 KB flash cache, halfword reads of the P-384 modulus can evict
    # the multiply loop on every iteration. Claim this object's flash constants
    # in initialized DRAM before the generated linker's flash wildcard sees them.
    rule = '    *libbearssl.a:ec_prime_i15.o(.irom.text.*)\n'
    def place_tables(source, target, env):
        path = Path(str(target[0]))
        text = path.read_text()
        if rule in text:
            return
        anchor = '    *(.data.*)\n'
        if text.count(anchor) != 1:
            raise ValueError('Cannot locate initialized DRAM in the generated linker script')
        path.write_text(text.replace(anchor, anchor + rule))
    env.Depends(ld, script)
    env.AddPostAction(ld, place_tables)
    def check(source, target, env):
        nm = Path(env.PioPlatform().get_package_dir('toolchain-xtensa')) / 'bin/xtensa-lx106-elf-nm'
        listing = subprocess.check_output([str(nm), '-n', str(target[0])], text=True)
        for curve in ('P256', 'P384', 'P521'):
            for table in ('P', 'R2', 'B'):
                symbol = f'{curve}_{table}'
                if not re.search(rf'^3ffe[0-9a-f]{{4}}\s+[dD]\s+{symbol}$', listing, re.M):
                    raise ValueError(f'Expected BearSSL curve table {symbol} in initialized DRAM')
        match = re.search(r'^([0-9a-fA-F]+)\s+\w\s+_text_end$', listing, re.M)
        if not match:
            raise ValueError('Cannot check WSS IRAM budget: missing _text_end')
        available, required = require_budget(int(match[1], 16), rx)
        print(f'WSS IRAM gate: capacity {available} B; required {required} B; margin {available-required} B')
    elf = '$BUILD_DIR/${PROGNAME}.elf'
    env.Depends(elf, [ld, script])
    env.AddPostAction(elf, check)

if 'Import' in globals():
    Import('env')
    register(env)
