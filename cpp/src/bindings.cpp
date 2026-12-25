// ============================================================
// pybind11 绑定：把 C++ 机制暴露给 Python
// ============================================================
// 编译后得到 dp_core.pyd / dp_core.so，
// Python 侧用法：
//     import dp_core
//     mech = dp_core.LaplaceMechanism(1.0, 1.0)
//     noisy = mech.perturb(42.0)
//
// 【TODO】
// 1. 安装 pybind11：pip install pybind11
// 2. 用 PYBIND11_MODULE 宏导出两个类
// 3. 先用简单的 CMake + pybind11_add_module，或者先用
//    python -m pip install pybind11 后用 setuptools。
//    前期也可以先用纯 Python 实现跑通，C++ 版作为第 3 天的优化。
// ============================================================

#include <pybind11/pybind11.h>
#include "dp/laplace.h"
#include "dp/exponential.h"

namespace py = pybind11;

PYBIND11_MODULE(dp_core, m) {
    m.doc() = "Differential privacy core mechanisms (C++)";

    // TODO: py::class_<dp::LaplaceMechanism>(m, "LaplaceMechanism")
    //           .def(py::init<double, double>())
    //           .def("perturb", &dp::LaplaceMechanism::perturb);

    // TODO: 同样导出 ExponentialMechanism
}
