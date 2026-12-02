#include "../OpenGarage/secplus2_counter.h"
#include <cassert>
#include <initializer_list>
#include <cstdio>

using namespace og_counter;

// A torn overwrite can leave the old record, an invalid record, or the new
// record. Initial files are verified in a temp file before publication.
struct Cut {};
struct Journal {
  Read markers = Read::Missing;
  Read state[2]{Read::Missing, Read::Missing};
  uint32_t bounds[2]{};
  int operations = 0, cut_at = -1, at_stage = -1;
  void cut(int stage) { if (operations == cut_at && at_stage == stage) throw Cut{}; }
  Read marker() { return markers; }
  Read read(unsigned slot, uint32_t &out) { out=bounds[slot]; return state[slot]; }
  bool write(unsigned slot, uint32_t upper) {
    ++operations; cut(0);
    if (state[slot]!=Read::Missing) state[slot]=Read::Invalid;
    cut(1);
    bounds[slot]=upper; state[slot]=Read::Valid; cut(2); return true;
  }
  bool seal() {
    ++operations; cut(0); cut(1); markers=Read::Valid; cut(2); return true;
  }
};

static uint32_t take(Counter &c) {
  uint32_t code;
  assert(c.take(code));
  return code;
}
static void test_interruptions(Journal base, bool used, uint32_t previous) {
  // Interrupt each actual write of startup or recovery, then boot twice.
  Journal reference=base;
  Counter normal; normal.service(reference);
  assert(!normal.fault);
  for (int op=base.operations+1; op<=reference.operations; ++op) {
    for (int stage=0; stage<3; ++stage) {
      Journal fs=base; fs.cut_at=op; fs.at_stage=stage;
      Counter first;
      try { first.service(fs); assert(false); } catch (Cut &) {}
      fs.cut_at=-1;
      Counter retry; retry.service(fs);
      uint32_t code=take(retry);
      assert(!used || code>previous);
      Counter again; again.service(fs); assert(take(again)>code);
    }
  }
}
int main() {
  Journal fs;
  test_interruptions(fs,false,0);
  Counter c; c.service(fs);
  assert(c.next==0 && c.limit==16 && fs.markers==Read::Valid);
  uint32_t last=0;
  for (unsigned i=0;i<12;++i) { last=take(c); assert(last==i); }
  c.service(fs); assert(c.next==12 && c.limit==32);
  Counter restart; restart.service(fs); assert(take(restart)==32);
  while (restart.next<restart.limit) last=take(restart);
  assert(!restart.take(last)); restart.service(fs); assert(take(restart)==last+1);
  last=restart.next-1;
  test_interruptions(fs,true,last);
  for (unsigned slot : {0U,1U}) {
    Journal broken=fs; broken.state[slot]=Read::Invalid;
    test_interruptions(broken,true,last);
    Counter recovered; recovered.service(broken); assert(take(recovered)>last);
  }
  fs.state[0]=fs.state[1]=Read::Missing;
  Counter lost; lost.service(fs); assert(lost.fault && !lost.take(last));
  Journal damaged; damaged.markers=Read::Invalid;
  Counter blocked; blocked.service(damaged); assert(blocked.fault && !blocked.take(last));
  Journal exhausted; exhausted.markers=Read::Valid;
  exhausted.state[0]=exhausted.state[1]=Read::Valid;
  exhausted.bounds[0]=end-batch; exhausted.bounds[1]=end;
  Counter final; final.service(exhausted); assert(final.fault && !final.take(last));
  puts("Counter journal: first use, interrupted writes, reboot, refill, damage and exhaustion passed");
}
