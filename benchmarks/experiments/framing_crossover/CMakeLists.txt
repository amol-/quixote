cmake_minimum_required(VERSION 3.28)
project(QuixoteFramingCrossover LANGUAGES CXX)
set(CMAKE_CXX_SCAN_FOR_MODULES OFF)
set(CMAKE_CXX_EXTENSIONS OFF)
include(CTest)
option(QUIXOTE_FRAMING_BUILD_PROBE "Build the native measurement probe" ON)
find_package(Quixote CONFIG REQUIRED COMPONENTS core parquet tbb)
find_package(ArrowAcero CONFIG REQUIRED)
find_package(ArrowCompute CONFIG REQUIRED)
find_package(Parquet CONFIG REQUIRED)

add_library(framing_reader OBJECT scan.cc)
target_include_directories(framing_reader PRIVATE
  "${QUIXOTE_SOURCE}/src" "${QUIXOTE_SOURCE}/src/parquet")
target_link_libraries(framing_reader PRIVATE Quixote::parquet)
target_compile_definitions(framing_reader PRIVATE NDEBUG)
set_target_properties(framing_reader PROPERTIES
  POSITION_INDEPENDENT_CODE YES CXX_VISIBILITY_PRESET hidden VISIBILITY_INLINES_HIDDEN YES)

if(QUIXOTE_FRAMING_BUILD_PROBE)
  find_package(Quixote CONFIG REQUIRED COMPONENTS arrow_adapter)
  add_executable(framing_probe "${QUIXOTE_SOURCE}/benchmarks/query_probe.cc"
    $<TARGET_OBJECTS:framing_reader>)
  target_include_directories(framing_probe PRIVATE "${QUIXOTE_SOURCE}/src")
  target_link_libraries(framing_probe PRIVATE Quixote::parquet Quixote::arrow Quixote::tbb
    ArrowAcero::arrow_acero_shared ArrowCompute::arrow_compute_shared
    Parquet::parquet_shared ${CMAKE_DL_LIBS})
endif()

foreach(backend plain tbb)
  add_executable(framing_${backend}
    "${QUIXOTE_REPO}/benchmarks/experiments/writer_compose/owning_frame/test.cc"
    $<TARGET_OBJECTS:framing_reader>)
  foreach(contract scan parquet parquet_corpus)
    add_executable(framing_${contract}_${backend}
      "${QUIXOTE_SOURCE}/tests/native/${contract}_test.cc"
      $<TARGET_OBJECTS:framing_reader>)
    if(contract STREQUAL "parquet_corpus")
      add_test(NAME framing_${contract}_${backend} COMMAND framing_${contract}_${backend}
        "${QUIXOTE_SOURCE}/tests/fixtures/parquet")
    else()
      add_test(NAME framing_${contract}_${backend} COMMAND framing_${contract}_${backend})
    endif()
    set_tests_properties(framing_${contract}_${backend} PROPERTIES TIMEOUT 90
      ENVIRONMENT "QUIXOTE_FRAME_IO=1")
  endforeach()
  foreach(contract "" _scan _parquet _parquet_corpus)
    set(target framing${contract}_${backend})
    target_include_directories(${target} PRIVATE
      "${QUIXOTE_SOURCE}/src" "${QUIXOTE_SOURCE}/tests/support")
    target_link_libraries(${target} PRIVATE Quixote::parquet)
    if(backend STREQUAL "tbb")
      target_compile_definitions(${target} PRIVATE QUIXOTE_TEST_TBB=1)
      target_link_libraries(${target} PRIVATE Quixote::tbb)
    endif()
  endforeach()
  target_link_libraries(framing_parquet_${backend} PRIVATE Parquet::parquet_shared Arrow::arrow_shared)
  foreach(mode complete cancel error)
    add_test(NAME framing_${backend}_${mode} COMMAND framing_${backend} "${QUIXOTE_FIXTURE}" ${mode})
    set_tests_properties(framing_${backend}_${mode} PROPERTIES TIMEOUT 30
      ENVIRONMENT "QUIXOTE_FRAME_IO=1")
  endforeach()
endforeach()
