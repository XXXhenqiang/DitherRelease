cmake_minimum_required(VERSION 3.16)
project(dp_release_core LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# TODO: 引入 pybind11
# 方式一：find_package(pybind11 CONFIG REQUIRED)
# 方式二（简单）：execute_process 查询 pybind11 的 include 路径
#   python -m pybind11 --includes

include_directories(cpp/include)

# TODO: pybind11_add_module(dp_core
#     cpp/src/laplace.cpp
#     cpp/src/exponential.cpp
#     cpp/src/bindings.cpp
# )

# 提示：第一周如果 C++ 编译环境没配好，先用 python/ 下的纯 Python
# 实现跑通全流程，CMake 这块不阻塞进度。
