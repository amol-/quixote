cmake_minimum_required(VERSION 3.28)
project(QuixoteCancelBoundary LANGUAGES CXX)
set(CMAKE_CXX_SCAN_FOR_MODULES OFF)
set(CMAKE_CXX_EXTENSIONS OFF)
set(QUIXOTE_TASK_TRACE ON)
find_package(Quixote CONFIG REQUIRED COMPONENTS core arrow_adapter parquet tbb)
find_package(ArrowAcero CONFIG REQUIRED)
find_package(ArrowCompute CONFIG REQUIRED)
find_package(Parquet CONFIG REQUIRED)
add_subdirectory("${QUIXOTE_SOURCE}/benchmarks/experiments/writer_compose/owning_probe" probe)

add_library(cancel_parent_runtime OBJECT "${QUIXOTE_PARENT_RUNTIME}")
target_compile_features(cancel_parent_runtime PRIVATE cxx_std_20)
target_compile_definitions(cancel_parent_runtime PRIVATE QUIXOTE_TASK_TRACE=1)
target_include_directories(cancel_parent_runtime PRIVATE "${QUIXOTE_SOURCE}/src")
target_link_libraries(cancel_parent_runtime PRIVATE Quixote::core)
set_target_properties(cancel_parent_runtime PROPERTIES
  CXX_VISIBILITY_PRESET hidden VISIBILITY_INLINES_HIDDEN ON)

add_executable(cancel_parent_query "${QUIXOTE_SOURCE}/benchmarks/query_probe.cc"
  "${QUIXOTE_SOURCE}/benchmarks/query_cancellation.cc"
  $<TARGET_OBJECTS:cancel_parent_runtime>)
target_compile_features(cancel_parent_query PRIVATE cxx_std_20)
target_compile_definitions(cancel_parent_query PRIVATE QUIXOTE_TASK_TRACE=1)
target_include_directories(cancel_parent_query PRIVATE "${QUIXOTE_SOURCE}/src")
target_link_libraries(cancel_parent_query PRIVATE Quixote::parquet Quixote::arrow
  Quixote::tbb ArrowAcero::arrow_acero_shared ArrowCompute::arrow_compute_shared
  Parquet::parquet_shared ${CMAKE_DL_LIBS})
if(APPLE)
  target_link_libraries(cancel_parent_query PRIVATE proc)
endif()
