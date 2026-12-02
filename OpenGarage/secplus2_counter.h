#pragma once
#include <stdint.h>

namespace og_counter {
// The on-flash format assumes a 16-code batch. Migrate existing records before changing it.
constexpr uint32_t batch = 16;
constexpr uint32_t low_water = 4;
constexpr uint32_t end = 1UL << 28;
enum class Read { Missing, Valid, Invalid };

// Store is scoped to one client ID. Each slot contains a verified exclusive limit.
// A sealed journal normally has two consecutive limits, one batch apart.
class Counter {
 public:
  uint32_t next = 0, limit = 0, writes = 0;
  bool fault = false;

  bool take(uint32_t &code) {
    if (fault || next == limit) return false;
    code = next++;
    return true;
  }

  template<class Store> void service(Store &store) {
    if (fault || limit - next > low_water) return;
    if (!initialized && !restore(store)) { fault = true; return; }
    if (limit >= end) { fault = next == limit; return; }
    if (!advance(store)) { fault = true; return; }
    if (!initialized && !sealed && !store.seal()) { fault = true; return; }
    initialized = true;
  }

 private:
  unsigned active = 0;
  bool initialized = false, sealed = false;

  template<class Store> bool advance(Store &store) {
    if (limit >= end || !store.write(active ^ 1, limit + batch)) return false;
    active ^= 1;
    limit += batch;
    ++writes;
    return true;
  }

  template<class Store> bool restore(Store &store) {
    const Read marker = store.marker();
    if (marker == Read::Invalid) return false;
    sealed = marker == Read::Valid;
    uint32_t bounds[2]{};
    const Read a = store.read(0, bounds[0]), b = store.read(1, bounds[1]);
    if (a == Read::Valid && b == Read::Valid) {
      active = bounds[1] > bounds[0];
      limit = bounds[active];
      if (limit - bounds[active ^ 1] != batch) return false;
    } else if (a == Read::Valid || b == Read::Valid) {
      active = b == Read::Valid;
      limit = bounds[active];
      // Replace the possibly lost newer slot before reserving again. This
      // restores adjacent limits even across successive interrupted recoveries.
      if (!advance(store)) return false;
    } else {
      if (sealed || a != Read::Missing || b != Read::Missing) return false;
      if (!store.write(0, 0)) return false;
      ++writes;
    }
    next = limit;
    return true;
  }
};
}
