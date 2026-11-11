# Standalone memory qualification: do not link a core built with another private ABI.
set(resizable_source "${CMAKE_SOURCE_DIR}/source")
find_package(Threads REQUIRED)
add_executable(resizable_buffer_test
  "${CMAKE_CURRENT_LIST_DIR}/buffer_test.cc"
  "${resizable_source}/src/memory.cc" "${resizable_source}/src/error.cc")
target_compile_features(resizable_buffer_test PRIVATE cxx_std_20)
target_include_directories(resizable_buffer_test PRIVATE
  "${resizable_source}/src" "${resizable_source}/include"
  "${resizable_source}/tests/support")
target_link_libraries(resizable_buffer_test PRIVATE Threads::Threads)
if(APPLE)
  target_link_options(resizable_buffer_test PRIVATE -Wl,-S)
else()
  target_link_options(resizable_buffer_test PRIVATE -Wl,--strip-debug)
endif()
add_test(NAME resizable_buffer COMMAND resizable_buffer_test)
set_tests_properties(resizable_buffer PROPERTIES LABELS experiments TIMEOUT 20)

add_executable(resizable_capacity_probe
  "${CMAKE_CURRENT_LIST_DIR}/capacity_probe.cc"
  "${resizable_source}/src/memory.cc" "${resizable_source}/src/error.cc")
target_compile_features(resizable_capacity_probe PRIVATE cxx_std_20)
target_include_directories(resizable_capacity_probe PRIVATE
  "${resizable_source}/src" "${resizable_source}/include")
target_link_libraries(resizable_capacity_probe PRIVATE Threads::Threads)
