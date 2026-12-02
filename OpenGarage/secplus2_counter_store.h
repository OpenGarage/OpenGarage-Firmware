#pragma once
#include "secplus2_counter.h"
#include "defines.h"
#include <FS.h>
#include <coredecls.h>

class Secplus2CounterStore {
 public:
  explicit Secplus2CounterStore(uint32_t id) : id(id) {}

  og_counter::Read read(unsigned slot, uint32_t &bound) const {
    return readRecord(slot ? 'b' : 'a', bound);
  }
  bool write(unsigned slot, uint32_t bound) const {
    return save(slot ? 'b' : 'a', bound);
  }
  og_counter::Read marker() const {
    uint32_t unused;
    return readRecord('m', unused);
  }
  bool seal() const { return save('m', 0); }

 private:
  struct Record { uint32_t format, id, bound, checksum; };
  uint32_t id;

  void path(char *out, char role) const {
    snprintf(out, 20, "/s2rc-%08lx-%c", static_cast<unsigned long>(id), role);
  }
  og_counter::Read readRecord(char role, uint32_t &bound, bool temp = false) const {
    char name[20]; path(name, temp ? 't' : role);
    if (!FILESYS.exists(name)) return og_counter::Read::Missing;
    File f = FILESYS.open(name, "r");
    Record r;
    if (!f || f.size()!=sizeof(r) ||
        f.read(reinterpret_cast<uint8_t*>(&r), sizeof(r))!=sizeof(r) ||
        r.format!=(0x52430100U | uint32_t(role)) || r.id!=id ||
        r.checksum!=crc32(&r, offsetof(Record,checksum)) ||
        r.bound>og_counter::end || r.bound%og_counter::batch ||
        (role=='m' && r.bound!=0)) return og_counter::Read::Invalid;
    bound = r.bound;
    return og_counter::Read::Valid;
  }
  bool save(char role, uint32_t bound) const {
    char name[20]; path(name, role);
    // A first creation is published only after verification. Existing
    // reservation slots alternate, so an interrupted overwrite has a peer.
    const bool creating = !FILESYS.exists(name);
    char dest[20]; path(dest, creating ? 't' : role);
    Record r{0x52430100U | uint32_t(role), id, bound, 0};
    r.checksum = crc32(&r, offsetof(Record,checksum));
    File f = FILESYS.open(dest, "w");
    if (!f || f.write(reinterpret_cast<const uint8_t*>(&r), sizeof(r))!=sizeof(r)) return false;
    f.flush(); f.close();
    uint32_t check;
    if (readRecord(role, check, creating)!=og_counter::Read::Valid || check!=bound) return false;
    if (!creating) return true;
    return FILESYS.rename(dest, name) &&
           readRecord(role, check)==og_counter::Read::Valid && check==bound;
  }
};
