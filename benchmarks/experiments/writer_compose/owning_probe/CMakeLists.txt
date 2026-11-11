cmake_minimum_required(VERSION 3.28)
project(QuixoteOwningProbe LANGUAGES CXX)
set(CMAKE_CXX_SCAN_FOR_MODULES OFF)
set(CMAKE_CXX_EXTENSIONS OFF)
set(QUIXOTE_ENGINE_SOURCE "${QUIXOTE_SOURCE}" CACHE PATH
  "Engine source matching the installed SDK's private headers")
find_package(Quixote CONFIG REQUIRED COMPONENTS core arrow_adapter parquet tbb)
find_package(ArrowAcero CONFIG REQUIRED)
find_package(ArrowCompute CONFIG REQUIRED)
find_package(Parquet CONFIG REQUIRED)
add_executable(owning_io_cache_probe EXCLUDE_FROM_ALL
  "${QUIXOTE_SOURCE}/benchmarks/io_cache_probe.cc")
target_compile_features(owning_io_cache_probe PRIVATE cxx_std_20)
add_executable(owning_io_copy_test EXCLUDE_FROM_ALL
  "${QUIXOTE_SOURCE}/benchmarks/experiments/io_cache/copy_test.cc")
target_compile_features(owning_io_copy_test PRIVATE cxx_std_20)
if(APPLE)
  target_link_libraries(owning_io_cache_probe PRIVATE proc)
endif()
add_executable(owning_query_probe "${QUIXOTE_SOURCE}/benchmarks/query_probe.cc"
  "${QUIXOTE_SOURCE}/benchmarks/query_cancellation.cc")
if(APPLE)
  target_link_libraries(owning_query_probe PRIVATE proc)
endif()
option(QUIXOTE_TASK_TRACE "Enable the matching SDK's diagnostic task recorder" OFF)
if(QUIXOTE_TASK_TRACE)
  target_compile_definitions(owning_query_probe PRIVATE QUIXOTE_TASK_TRACE=1)
endif()
target_include_directories(owning_query_probe PRIVATE "${QUIXOTE_ENGINE_SOURCE}/src")
target_link_libraries(owning_query_probe PRIVATE Quixote::parquet Quixote::arrow Quixote::tbb
  ArrowAcero::arrow_acero_shared ArrowCompute::arrow_compute_shared
  Parquet::parquet_shared ${CMAKE_DL_LIBS})
add_executable(owning_write_probe EXCLUDE_FROM_ALL "${QUIXOTE_SOURCE}/benchmarks/write_probe.cc")
target_link_libraries(owning_write_probe PRIVATE Quixote::parquet Quixote::arrow Quixote::tbb
  Parquet::parquet_shared ${CMAKE_DL_LIBS})
add_executable(owning_write_mixed EXCLUDE_FROM_ALL "${QUIXOTE_SOURCE}/benchmarks/experiments/writer_prepare/mixed.cc")
if(DEFINED QUIXOTE_MATCHED_MIXED_SOURCE)
  add_executable(owning_matched_write_mixed EXCLUDE_FROM_ALL "${QUIXOTE_MATCHED_MIXED_SOURCE}")
  target_link_libraries(owning_matched_write_mixed PRIVATE Quixote::parquet Quixote::arrow Quixote::tbb
    Parquet::parquet_shared ${CMAKE_DL_LIBS})
endif()
target_link_libraries(owning_write_mixed PRIVATE Quixote::parquet Quixote::arrow Quixote::tbb
  ArrowAcero::arrow_acero_shared ArrowCompute::arrow_compute_shared
  Parquet::parquet_shared ${CMAKE_DL_LIBS})
target_include_directories(owning_write_mixed PRIVATE "${QUIXOTE_ENGINE_SOURCE}/src")
if(QUIXOTE_TASK_TRACE)
  target_compile_definitions(owning_write_mixed PRIVATE QUIXOTE_TASK_TRACE=1)
endif()
add_executable(owning_collect_metadata EXCLUDE_FROM_ALL
  "${QUIXOTE_SOURCE}/benchmarks/experiments/allocation_cost/collect_metadata.cc")
target_include_directories(owning_collect_metadata PRIVATE
  "${QUIXOTE_ENGINE_SOURCE}/src" "${QUIXOTE_SOURCE}/tests/support")
target_link_libraries(owning_collect_metadata PRIVATE Quixote::core)
add_executable(owning_q6_probe EXCLUDE_FROM_ALL
  "${QUIXOTE_SOURCE}/benchmarks/experiments/q6/probe.cc")
target_link_libraries(owning_q6_probe PRIVATE Quixote::parquet Quixote::arrow Quixote::tbb
  ArrowAcero::arrow_acero_shared ArrowCompute::arrow_compute_shared
  Parquet::parquet_shared ${CMAKE_DL_LIBS})
if(DEFINED QUIXOTE_RESEARCH_SOURCE)
  foreach(probe IN ITEMS owning_file_cancel_probe owning_advice_probe)
    add_executable(${probe} EXCLUDE_FROM_ALL
      "${QUIXOTE_SOURCE}/benchmarks/experiments/file_cancellation/probe.cc"
      "${QUIXOTE_RESEARCH_SOURCE}/experiments/page_scan.cc"
      "${QUIXOTE_RESEARCH_SOURCE}/experiments/page_pipeline.cc")
    target_include_directories(${probe} PRIVATE
      "${QUIXOTE_SOURCE}/benchmarks" "${QUIXOTE_ENGINE_SOURCE}/src"
      "${QUIXOTE_RESEARCH_SOURCE}/experiments")
    target_link_libraries(${probe} PRIVATE Quixote::core
      ArrowAcero::arrow_acero_shared ArrowCompute::arrow_compute_shared
      Parquet::parquet_shared)
    if(APPLE)
      target_link_libraries(${probe} PRIVATE proc)
    endif()
  endforeach()
endif()
