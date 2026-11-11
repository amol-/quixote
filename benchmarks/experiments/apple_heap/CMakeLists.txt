cmake_minimum_required(VERSION 3.28)
project(QuixoteAppleHeap LANGUAGES CXX)
if(NOT APPLE)
  message(FATAL_ERROR "This observer is qualified only against native Apple libmalloc")
endif()
set(CMAKE_CXX_SCAN_FOR_MODULES OFF)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
find_package(Quixote CONFIG REQUIRED COMPONENTS core parquet tbb arrow_adapter)
find_package(ArrowAcero CONFIG REQUIRED)
find_package(ArrowCompute CONFIG REQUIRED)
find_package(Parquet CONFIG REQUIRED)

add_executable(heap_calibrate calibrate.cc)
target_include_directories(heap_calibrate PRIVATE "${QUIXOTE_SOURCE}/src")
target_link_libraries(heap_calibrate PRIVATE Quixote::core Arrow::arrow_shared)

add_executable(heap_query_probe query_probe.cc)
target_include_directories(heap_query_probe PRIVATE
  "${QUIXOTE_SOURCE}/src" "${QUIXOTE_SOURCE}/benchmarks"
  "${QUIXOTE_RESEARCH_INCLUDE}")
target_link_libraries(heap_query_probe PRIVATE
  Quixote::parquet Quixote::arrow Quixote::tbb
  "${QUIXOTE_PAGE_PREFIX}/libnumeric_pipeline.a"
  "${QUIXOTE_PAGE_PREFIX}/libbounded_source.a"
  "${QUIXOTE_PAGE_PREFIX}/libtrace_node.a"
  "${QUIXOTE_PAGE_PREFIX}/libparquet_scan.a"
  "${QUIXOTE_PAGE_PREFIX}/libpage_scan.a"
  "${QUIXOTE_PAGE_PREFIX}/libpage_pipeline.a"
  ArrowAcero::arrow_acero_shared ArrowCompute::arrow_compute_shared
  Parquet::parquet_shared ${CMAKE_DL_LIBS})
