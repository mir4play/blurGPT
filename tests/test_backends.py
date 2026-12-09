from types import SimpleNamespace

import core.backends as backends


def _device_api(available, count=0):
    return SimpleNamespace(
        is_available=lambda: available,
        device_count=lambda: count,
    )


def _torch_module(*, cuda_available=False, cuda_count=0, cuda_version=None,
                  hip_version=None, xpu_available=False, xpu_count=0):
    return SimpleNamespace(
        __version__="2.8.0",
        version=SimpleNamespace(cuda=cuda_version, hip=hip_version),
        cuda=_device_api(cuda_available, cuda_count),
        xpu=_device_api(xpu_available, xpu_count),
    )


def test_inspect_backend_capabilities_reports_cpu_only_build():
    capabilities = backends.inspect_backend_capabilities(
        _torch_module(cuda_version=None)
    )

    assert capabilities.pytorch_available is True
    assert capabilities.cpu_available is True
    assert capabilities.cuda_available is False
    assert capabilities.rocm_available is False
    assert capabilities.xpu_available is False
    assert capabilities.cuda_api_available is False


def test_inspect_backend_capabilities_identifies_cuda_devices():
    capabilities = backends.inspect_backend_capabilities(
        _torch_module(cuda_available=True, cuda_count=2, cuda_version="12.8")
    )

    assert capabilities.cuda_available is True
    assert capabilities.rocm_available is False
    assert capabilities.cuda_api_available is True
    assert capabilities.cuda_api_backend_name == "CUDA"
    assert capabilities.cuda_api_device_count == 2
    assert capabilities.cuda_runtime_version == "12.8"


def test_inspect_backend_capabilities_distinguishes_rocm_from_cuda_api():
    capabilities = backends.inspect_backend_capabilities(
        _torch_module(cuda_available=True, cuda_count=1, hip_version="6.3")
    )

    assert capabilities.cuda_available is False
    assert capabilities.rocm_available is True
    assert capabilities.cuda_api_available is True
    assert capabilities.cuda_api_backend_name == "ROCm"
    assert capabilities.cuda_api_device_count == 1
    assert capabilities.rocm_runtime_version == "6.3"


def test_inspect_backend_capabilities_reports_xpu_without_selecting_it():
    capabilities = backends.inspect_backend_capabilities(
        _torch_module(xpu_available=True, xpu_count=1)
    )

    assert capabilities.xpu_available is True
    assert capabilities.xpu_device_count == 1
    assert capabilities.cuda_api_available is False


def test_inspect_backend_capabilities_preserves_probe_errors():
    def fail_probe():
        raise RuntimeError("driver mismatch")

    failing_api = SimpleNamespace(
        is_available=fail_probe,
        device_count=lambda: 1,
    )
    torch_module = SimpleNamespace(
        __version__="2.8.0",
        version=SimpleNamespace(cuda="12.8", hip=None),
        cuda=failing_api,
    )

    capabilities = backends.inspect_backend_capabilities(torch_module)

    assert capabilities.cuda_available is False
    assert capabilities.cuda_probe_error == "RuntimeError: driver mismatch"


def test_inspect_backend_capabilities_reports_torch_import_failure(monkeypatch):
    def fail_import(_name):
        raise ModuleNotFoundError("No module named 'torch'")

    monkeypatch.setattr(backends, "import_module", fail_import)

    capabilities = backends.inspect_backend_capabilities()

    assert capabilities.pytorch_available is False
    assert capabilities.cpu_available is False
    assert capabilities.cuda_api_available is False
    assert "ModuleNotFoundError" in capabilities.torch_import_error


def test_inspect_backend_capabilities_zero_device_count_not_available():
    """is_available=True with device_count=0 must not report the backend as available."""
    capabilities = backends.inspect_backend_capabilities(
        _torch_module(cuda_available=True, cuda_count=0, cuda_version="12.8")
    )

    assert capabilities.cuda_available is False
    assert capabilities.rocm_available is False
    assert capabilities.cuda_api_available is False
    assert capabilities.cuda_api_device_count == 0
    assert capabilities.cuda_probe_error is None


def test_inspect_backend_capabilities_negative_device_count_clamped_not_available():
    """Negative device_count is clamped to 0 and must not report the backend as available."""
    capabilities = backends.inspect_backend_capabilities(
        _torch_module(cuda_available=True, cuda_count=-3, cuda_version="12.8")
    )

    assert capabilities.cuda_available is False
    assert capabilities.rocm_available is False
    assert capabilities.cuda_api_available is False
    assert capabilities.cuda_api_device_count == 0
    assert capabilities.cuda_probe_error is None


def test_inspect_backend_capabilities_prefers_rocm_when_both_versions_present():
    """When both CUDA and HIP version strings are present, treat the CUDA API as ROCm."""
    capabilities = backends.inspect_backend_capabilities(
        _torch_module(
            cuda_available=True,
            cuda_count=1,
            cuda_version="12.8",
            hip_version="6.3",
        )
    )

    assert capabilities.cuda_available is False
    assert capabilities.rocm_available is True
    assert capabilities.cuda_api_available is True
    assert capabilities.cuda_api_backend_name == "ROCm"
    assert capabilities.cuda_runtime_version == "12.8"
    assert capabilities.rocm_runtime_version == "6.3"


def test_inspect_backend_capabilities_preserves_xpu_probe_errors():
    def fail_probe():
        raise RuntimeError("xpu driver mismatch")

    failing_api = SimpleNamespace(
        is_available=fail_probe,
        device_count=lambda: 1,
    )
    torch_module = SimpleNamespace(
        __version__="2.8.0",
        version=SimpleNamespace(cuda=None, hip=None),
        cuda=_device_api(False, 0),
        xpu=failing_api,
    )

    capabilities = backends.inspect_backend_capabilities(torch_module)

    assert capabilities.xpu_available is False
    assert capabilities.xpu_device_count == 0
    assert capabilities.xpu_probe_error == "RuntimeError: xpu driver mismatch"
    assert capabilities.cuda_api_available is False


def test_inspect_backend_capabilities_device_count_exception_after_available():
    """If device_count raises after is_available returns True, report probe error and not available."""
    def fail_count():
        raise RuntimeError("count failed")

    failing_api = SimpleNamespace(
        is_available=lambda: True,
        device_count=fail_count,
    )
    torch_module = SimpleNamespace(
        __version__="2.8.0",
        version=SimpleNamespace(cuda="12.8", hip=None),
        cuda=failing_api,
    )

    capabilities = backends.inspect_backend_capabilities(torch_module)

    assert capabilities.cuda_available is False
    assert capabilities.cuda_api_available is False
    assert capabilities.cuda_api_device_count == 0
    assert capabilities.cuda_probe_error == "RuntimeError: count failed"


def test_inspect_backend_capabilities_non_callable_device_api_not_available():
    """Non-callable is_available or device_count must not report the backend as available."""
    bad_api = SimpleNamespace(
        is_available="not a function",
        device_count=lambda: 1,
    )
    torch_module = SimpleNamespace(
        __version__="2.8.0",
        version=SimpleNamespace(cuda="12.8", hip=None),
        cuda=bad_api,
    )

    capabilities = backends.inspect_backend_capabilities(torch_module)

    assert capabilities.cuda_available is False
    assert capabilities.cuda_api_available is False
    assert capabilities.cuda_api_device_count == 0
    assert capabilities.cuda_probe_error is None


def test_inspect_backend_capabilities_whitespace_versions_normalized_to_none():
    """Whitespace or empty version strings are normalized to None."""
    capabilities = backends.inspect_backend_capabilities(
        _torch_module(
            cuda_available=True,
            cuda_count=1,
            cuda_version="   ",
            hip_version="",
        )
    )

    assert capabilities.cuda_runtime_version is None
    assert capabilities.rocm_runtime_version is None
    assert capabilities.cuda_available is True
    assert capabilities.rocm_available is False
    assert capabilities.cuda_api_available is True
