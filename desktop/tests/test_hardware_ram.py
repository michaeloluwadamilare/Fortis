import builtins

from engine import hardware


def test_ram_detected_via_sysconf_on_macos(monkeypatch):
    monkeypatch.setattr(hardware.platform, "system", lambda: "Darwin")
    sizes = {"SC_PAGE_SIZE": 16384, "SC_PHYS_PAGES": 16 * 1024 ** 3 // 16384}
    # raising=False: os.sysconf does not exist on Windows.
    monkeypatch.setattr(hardware.os, "sysconf", lambda name: sizes[name], raising=False)
    assert hardware._ram_gb() == 16.0


def test_ram_falls_back_to_proc_meminfo(monkeypatch, tmp_path):
    monkeypatch.setattr(hardware.platform, "system", lambda: "Linux")

    def no_sysconf(name):
        raise ValueError(name)

    monkeypatch.setattr(hardware.os, "sysconf", no_sysconf, raising=False)
    meminfo = tmp_path / "meminfo"
    meminfo.write_text("MemTotal:       32 * 1024 * 1024 kB\n".replace("32 * 1024 * 1024", str(32 * 1024 * 1024)))
    real_open = builtins.open
    monkeypatch.setattr(builtins, "open", lambda p, *a, **k: real_open(meminfo if p == "/proc/meminfo" else p, *a, **k))
    assert hardware._ram_gb() == 32.0


def test_ram_default_when_undetectable(monkeypatch):
    monkeypatch.setattr(hardware.platform, "system", lambda: "Darwin")

    def fail(*a, **k):
        raise OSError("unavailable")

    monkeypatch.setattr(hardware.os, "sysconf", fail, raising=False)
    monkeypatch.setattr(builtins, "open", fail)
    assert hardware._ram_gb() == 8.0


def test_real_machine_ram_is_detected_not_defaulted(caplog):
    import os
    if not hasattr(os, "sysconf"):  # Windows: detected via GlobalMemoryStatusEx
        with caplog.at_level("WARNING"):
            assert hardware._ram_gb() > 0
        assert "Could not detect system RAM" not in caplog.text
        return
    expected = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1024 ** 3
    assert abs(hardware._ram_gb() - expected) < 0.01
