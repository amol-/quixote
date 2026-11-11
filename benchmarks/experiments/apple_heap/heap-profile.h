#pragma once
// Research-only native allocator event recording. Never linked into the engine.
#include <atomic>
#include <bit>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <dlfcn.h>
#include <filesystem>
#include <memory>
#include <stdexcept>
#include <string>

namespace heap_recording {
using Logger=void(uint32_t,uintptr_t,uintptr_t,uintptr_t,uintptr_t,uint32_t);
struct Event { uint64_t type,a,b,c,result; };
static_assert(sizeof(Event)==40 && std::endian::native==std::endian::little);
#ifndef QUIXOTE_HEAP_EVENT_CAPACITY
#define QUIXOTE_HEAP_EVENT_CAPACITY (1U << 22)
#endif
constexpr size_t capacity=QUIXOTE_HEAP_EVENT_CAPACITY;
inline Event* events=nullptr;
inline std::atomic_flag lock=ATOMIC_FLAG_INIT;
inline bool enabled=false;
inline size_t count=0,dropped=0;
inline const char* labels[32];
inline size_t label_count=0;
inline void acquire(){while(lock.test_and_set(std::memory_order_acquire)) {}}
inline void release(){lock.clear(std::memory_order_release);}
inline void append(Event e){if(count<capacity)events[count++]=e;else ++dropped;}
inline void callback(uint32_t type,uintptr_t a,uintptr_t b,uintptr_t c,uintptr_t result,uint32_t) {
 acquire();if(enabled)append({type,a,b,c,result});release();
}
inline void marker(const char* label) {
 if(label_count==32)std::abort();
 labels[label_count]=label;append({uint64_t(1)<<63,label_count++,0,0,0});
}
}
class HeapAccounting {
 public:
 explicit HeapAccounting(const char* prefix):prefix_(prefix?prefix:"") {
  using namespace heap_recording;
  if(!std::filesystem::path(prefix_).is_absolute() || std::filesystem::exists(prefix_+".events"))throw std::runtime_error("new absolute heap prefix required");
  slot_=static_cast<Logger**>(dlsym(RTLD_DEFAULT,"malloc_logger"));
  Dl_info info{};
  if(!slot_ || *slot_ || !dladdr(slot_,&info))throw std::runtime_error("native malloc logger unavailable or occupied");
  image_=info.dli_fname;
  buffer_=std::make_unique_for_overwrite<Event[]>(capacity);
  acquire();if(enabled || count)std::abort();events=buffer_.get();enabled=true;marker("begin");release();
  std::atomic_ref<Logger*>(*slot_).store(callback,std::memory_order_release);
 }
 HeapAccounting(const HeapAccounting&)=delete;
 HeapAccounting& operator=(const HeapAccounting&)=delete;
 ~HeapAccounting(){Stop();}
 void Dump(const char* label){using namespace heap_recording;acquire();if(!enabled)std::abort();marker(label);release();}
 void Stop() {
  if(!slot_)return;
  using namespace heap_recording;
  acquire();marker("tracking-stop");enabled=false;release();
  std::atomic_ref<Logger*>(*slot_).store(nullptr,std::memory_order_release);slot_=nullptr;
  auto* f=std::fopen((prefix_+".events").c_str(),"wb");if(!f)std::abort();
  const char magic[]="QHEAP001";const uint64_t n=count,missed=dropped;
  if(std::fwrite(magic,1,8,f)!=8 || std::fwrite(&n,8,1,f)!=1 || std::fwrite(&missed,8,1,f)!=1 || std::fwrite(events,sizeof(Event),count,f)!=count || std::fclose(f))std::abort();
  f=std::fopen((prefix_+".meta.json").c_str(),"wb");if(!f)std::abort();
  std::fprintf(f,"{\"logger_image\":\"%s\",\"capacity\":%zu,\"recorder_storage_bytes\":%zu,\"labels\":[",image_,capacity,capacity*sizeof(Event));
  for(size_t i=0;i<label_count;++i)std::fprintf(f,"%s\"%s\"",i?",":"",labels[i]);
  std::fprintf(f,"]}\n");if(std::fclose(f))std::abort();
  events=nullptr;buffer_.reset();
 }
 private:
 std::string prefix_;
 std::unique_ptr<heap_recording::Event[]> buffer_;
 heap_recording::Logger** slot_=nullptr;
 const char* image_=nullptr;
};
