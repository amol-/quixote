#include "heap-profile.h"
#include "memory.h"
#include <arrow/buffer.h>
#include <arrow/memory_pool.h>
#include <array>
#include <barrier>
#include <memory_resource>
#include <thread>
#include <vector>

int main(int argc,char** argv) {
 if(argc!=2)return 2;
 using namespace quixote;using namespace quixote::detail;
 auto ledger=std::make_shared<MemoryLedger>();auto budget=std::make_shared<QueryBudget>(ledger,1<<20);
 auto upstream=NewDeleteResource();auto* pool=arrow::system_memory_pool();
 {auto warm=arrow::AllocateBuffer(1,pool);if(!warm.ok())return 3;}
 std::array<uintptr_t,8> addresses{};std::array<uintptr_t,4> workers{};
 HeapAccounting heap(argv[1]);heap.Dump("empty");
 auto owned=MutableBuffer::Allocate(budget,65536,64,upstream).Freeze();addresses[0]=reinterpret_cast<uintptr_t>(owned.data());heap.Dump("quixote-owned");
 {auto transient=MutableBuffer::Allocate(budget,65536,64,upstream).Freeze();addresses[1]=reinterpret_cast<uintptr_t>(transient.data());}
 heap.Dump("quixote-transient-released");
 auto alias=owned.Slice(0,1);owned.Export();heap.Dump("quixote-held-alias");owned={};heap.Dump("quixote-first-release");alias={};heap.Dump("quixote-final-release");
 {BudgetResource resource(budget);std::pmr::vector<std::byte> bytes(&resource);bytes.resize(65536);addresses[2]=reinterpret_cast<uintptr_t>(bytes.data());heap.Dump("pmr-owned");}
 heap.Dump("pmr-released");
 auto allocated=arrow::AllocateBuffer(65536,pool);if(!allocated.ok())return 3;
 std::shared_ptr<arrow::Buffer> arrow_owned=std::move(allocated).ValueOrDie();addresses[3]=reinterpret_cast<uintptr_t>(arrow_owned->data());heap.Dump("arrow-owned");
 auto arrow_alias=arrow::SliceBuffer(arrow_owned,0,1);arrow_owned.reset();heap.Dump("arrow-first-release");arrow_alias.reset();heap.Dump("arrow-final-release");
 auto* raw=std::calloc(16,4096);if(!raw)std::abort();addresses[4]=reinterpret_cast<uintptr_t>(raw);heap.Dump("calloc-owned");
 raw=std::realloc(raw,131072);if(!raw)std::abort();addresses[5]=reinterpret_cast<uintptr_t>(raw);heap.Dump("realloc-grown");std::free(raw);heap.Dump("raw-released");
 void* aligned=nullptr;if(posix_memalign(&aligned,64,65536))std::abort();addresses[6]=reinterpret_cast<uintptr_t>(aligned);heap.Dump("aligned-owned");std::free(aligned);heap.Dump("aligned-released");
 heap.Dump("before-workers");
 std::barrier barrier(4);std::array<std::thread,4> threads;
 for(unsigned i=0;i<4;++i)threads[i]=std::thread([&,i]{auto* p=std::malloc(65536);if(!p)std::abort();workers[i]=reinterpret_cast<uintptr_t>(p);barrier.arrive_and_wait();std::free(p);});
 for(auto& t:threads)t.join();heap.Dump("after-workers");heap.Stop();
 std::printf("{\"addresses\":[");for(unsigned i=0;i<addresses.size();++i)std::printf("%s%llu",i?",":"",(unsigned long long)addresses[i]);
 std::printf("],\"workers\":[");for(unsigned i=0;i<workers.size();++i)std::printf("%s%llu",i?",":"",(unsigned long long)workers[i]);std::printf("]}\n");
}
