if(NOT QUIXOTE_BUILD_BENCHMARKS OR NOT BUILD_TESTING OR
   NOT QUIXOTE_BUILD_PARQUET OR NOT QUIXOTE_BUILD_TBB)
  return()
endif()

foreach(mode native portable)
  add_executable(writer_prepare_kernel_${mode}_test
    benchmarks/experiments/writer_prepare/pack_valid_test.cc)
  target_include_directories(writer_prepare_kernel_${mode}_test PRIVATE tests/support)
  target_compile_features(writer_prepare_kernel_${mode}_test PRIVATE cxx_std_20)
  if(mode STREQUAL "portable")
    target_compile_definitions(writer_prepare_kernel_${mode}_test PRIVATE QUIXOTE_DISABLE_WRITER_PACK_SIMD=1)
  endif()
endforeach()

set(writer_prepare_dir ${CMAKE_CURRENT_SOURCE_DIR}/benchmarks/experiments/writer_prepare)
add_library(writer_prepare_codec OBJECT
  ${writer_prepare_dir}/overlay/parquet/write_delta.cc
  ${writer_prepare_dir}/overlay/parquet/write_metadata.cc)
target_include_directories(writer_prepare_codec PRIVATE
  ${writer_prepare_dir}/overlay ${CMAKE_CURRENT_SOURCE_DIR}/src)
target_link_libraries(writer_prepare_codec PRIVATE Quixote::parquet)
foreach(mode control simd)
  add_library(writer_prepare_${mode} OBJECT ${writer_prepare_dir}/overlay/parquet/write.cc)
  target_include_directories(writer_prepare_${mode} PRIVATE
    ${writer_prepare_dir}/overlay ${CMAKE_CURRENT_SOURCE_DIR}/src ${CMAKE_CURRENT_SOURCE_DIR}/src/parquet)
  target_link_libraries(writer_prepare_${mode} PRIVATE Quixote::parquet zstd::libzstd_static)
  if(mode STREQUAL "simd")
    target_compile_definitions(writer_prepare_${mode} PRIVATE QUIXOTE_WRITER_PACK_VALID=1)
  endif()
  foreach(kind probe mixed plain_test tbb_test)
    if(kind STREQUAL "probe")
      set(main benchmarks/write_probe.cc)
    elseif(kind STREQUAL "mixed")
      set(main ${writer_prepare_dir}/mixed.cc)
    else()
      set(main tests/native/parquet_write_test.cc)
    endif()
    set(target writer_prepare_${mode}_${kind})
    add_executable(${target} ${main}
      $<TARGET_OBJECTS:writer_prepare_codec> $<TARGET_OBJECTS:writer_prepare_${mode}>)
    target_include_directories(${target} BEFORE PRIVATE
      ${writer_prepare_dir}/overlay ${CMAKE_CURRENT_SOURCE_DIR}/src ${CMAKE_CURRENT_SOURCE_DIR}/tests/support)
    target_link_libraries(${target} PRIVATE Quixote::parquet Quixote::arrow Quixote::tbb
      Parquet::parquet_shared Arrow::arrow_shared ${CMAKE_DL_LIBS})
    if(kind STREQUAL "tbb_test")
      target_compile_definitions(${target} PRIVATE QUIXOTE_TEST_TBB=1)
    endif()
    if(APPLE)
      target_link_options(${target} PRIVATE -Wl,-S)
    else()
      target_link_options(${target} PRIVATE -Wl,--strip-debug)
    endif()
  endforeach()
endforeach()
