# The project has no C++ modules; GCC's scan flags bypass ccache.
if(NOT DEFINED CMAKE_CXX_SCAN_FOR_MODULES)
  set(CMAKE_CXX_SCAN_FOR_MODULES OFF)
endif()

# Cache compilation without changing optimization flags or debug paths.
find_program(QUIXOTE_CCACHE NAMES ccache
  HINTS "${CMAKE_CURRENT_SOURCE_DIR}/prefix/ccache")
if(QUIXOTE_CCACHE)
  set(quixote_ccache_max_size 8GiB)
  if("$ENV{GITHUB_ACTIONS}" STREQUAL "true")
    set(quixote_ccache_max_size 2GiB)
  endif()
  foreach(language C CXX)
    if(NOT DEFINED CMAKE_${language}_COMPILER_LAUNCHER)
      set(CMAKE_${language}_COMPILER_LAUNCHER
        "${QUIXOTE_CCACHE};max_size=${quixote_ccache_max_size};compiler_check=content")
    endif()
  endforeach()
endif()

option(QUIXOTE_DEVELOPER_MODE "Check local build storage before development builds" OFF)
if(QUIXOTE_DEVELOPER_MODE)
  if(NOT QUIXOTE_CCACHE)
    message(FATAL_ERROR "Development builds require ccache; see docs/development.md")
  endif()
  if(CMAKE_SYSTEM_NAME STREQUAL "Linux" AND
     CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang" AND
     NOT DEFINED CMAKE_LINKER_TYPE)
    find_program(QUIXOTE_MOLD NAMES ld.mold
      HINTS "${CMAKE_CURRENT_SOURCE_DIR}/prefix/mold/bin" REQUIRED)
    cmake_path(GET QUIXOTE_MOLD PARENT_PATH quixote_mold_directory)
    add_link_options("-B${quixote_mold_directory}" "-fuse-ld=mold")
  endif()
  find_program(QUIXOTE_UV NAMES uv REQUIRED)
  set(QUIXOTE_WORKSPACE_ROOT "${CMAKE_CURRENT_SOURCE_DIR}" CACHE PATH
    "Checkout containing the shared build directory")
  set(QUIXOTE_WORKSPACE_BUILD_DIRECTORY "${QUIXOTE_WORKSPACE_ROOT}/build" CACHE PATH
    "Shared directory covered by the build budget")
  set(workspace_check "${QUIXOTE_UV}" run --directory "${QUIXOTE_WORKSPACE_ROOT}"
    --no-sync python "${CMAKE_CURRENT_SOURCE_DIR}/scripts/workspace.py"
    check --root "${QUIXOTE_WORKSPACE_ROOT}"
    --build-directory "${QUIXOTE_WORKSPACE_BUILD_DIRECTORY}")
  execute_process(COMMAND ${workspace_check}
    COMMAND_ERROR_IS_FATAL ANY)
  add_custom_target(quixote_workspace_check
    COMMAND ${workspace_check} VERBATIM)

  function(quixote_guard_build_targets directory)
    get_property(targets DIRECTORY "${directory}" PROPERTY BUILDSYSTEM_TARGETS)
    foreach(target IN LISTS targets)
      if(NOT target STREQUAL "quixote_workspace_check")
        add_dependencies(${target} quixote_workspace_check)
      endif()
    endforeach()
    get_property(subdirectories DIRECTORY "${directory}" PROPERTY SUBDIRECTORIES)
    foreach(subdirectory IN LISTS subdirectories)
      quixote_guard_build_targets("${subdirectory}")
    endforeach()
  endfunction()
endif()
