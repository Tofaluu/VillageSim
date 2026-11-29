# Builds village-quantize against llama.cpp's core library only (see main.cpp for why).
#   cmake -S tools/finetune/quantize -B <build dir> -DLLAMA_CPP=C:/Users/Tofalu/ml/llama.cpp
#   cmake --build <build dir> --config Release --target village-quantize
cmake_minimum_required(VERSION 3.14)
project(village_quantize CXX C)
set(LLAMA_CPP "C:/Users/Tofalu/ml/llama.cpp" CACHE PATH "a clone of llama.cpp")
set(LLAMA_BUILD_COMMON OFF CACHE BOOL "" FORCE)
set(LLAMA_BUILD_TOOLS OFF CACHE BOOL "" FORCE)
set(LLAMA_BUILD_TESTS OFF CACHE BOOL "" FORCE)
set(LLAMA_BUILD_EXAMPLES OFF CACHE BOOL "" FORCE)
set(LLAMA_BUILD_SERVER OFF CACHE BOOL "" FORCE)
set(LLAMA_CURL OFF CACHE BOOL "" FORCE)
set(GGML_CUDA OFF CACHE BOOL "" FORCE)
set(BUILD_SHARED_LIBS OFF CACHE BOOL "" FORCE)
add_subdirectory(${LLAMA_CPP} llama-build)
add_executable(village-quantize main.cpp)
target_link_libraries(village-quantize PRIVATE llama)
