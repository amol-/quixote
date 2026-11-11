"""Storage policy checks use real files and the caller's available disk space."""
import importlib.util
import os
from pathlib import Path
import shutil

import pytest

spec = importlib.util.spec_from_file_location(
    'workspace', Path(__file__).resolve().parents[2] / 'scripts/workspace.py')
workspace = importlib.util.module_from_spec(spec)
spec.loader.exec_module(workspace)


def test_usage_counts_hardlinks_once_and_does_not_follow_symlinks(tmp_path):
    build = tmp_path / 'build'
    build.mkdir()
    data = build / 'object.o'
    data.write_bytes(b'x' * 65536)
    os.link(data, build / 'same-object.o')
    outside = tmp_path / 'outside'
    outside.mkdir()
    (outside / 'large').write_bytes(b'y' * 1048576)
    (build / 'external').symlink_to(outside, target_is_directory=True)
    assert workspace.allocated_bytes(build) == data.stat().st_blocks * 512


def test_over_budget_rejects_build_without_removing_files(tmp_path):
    build = tmp_path / 'build'
    build.mkdir()
    data = build / 'object.o'
    data.write_bytes(b'x' * 65536)
    with pytest.raises(RuntimeError, match='build budget'):
        workspace.check(tmp_path, max_build_bytes=32768, min_free_bytes=0)
    assert data.read_bytes() == b'x' * 65536


def test_insufficient_headroom_rejects_even_an_empty_build(tmp_path):
    with pytest.raises(RuntimeError, match='free space'):
        workspace.check(tmp_path, max_build_bytes=1048576,
                        min_free_bytes=shutil.disk_usage(tmp_path).total + 1)


def test_within_budget_allows_reuse_of_existing_build(tmp_path):
    (tmp_path / 'build').mkdir()
    (tmp_path / 'build' / 'marker').write_bytes(b'keep')
    workspace.check(tmp_path, max_build_bytes=1048576, min_free_bytes=0)
    assert (tmp_path / 'build' / 'marker').read_bytes() == b'keep'


def test_shared_build_budget_includes_other_source_trees(tmp_path):
    source = tmp_path / 'source'
    (source / 'build').mkdir(parents=True)
    shared = tmp_path / 'shared'
    shared.mkdir()
    data = shared / 'other-source.o'
    data.write_bytes(b'x' * 65536)
    with pytest.raises(RuntimeError, match='build budget'):
        workspace.check(source, max_build_bytes=32768, min_free_bytes=0,
                        build_directory=shared)
    assert data.read_bytes() == b'x' * 65536


@pytest.mark.parametrize('root_free,build_free,allowed', [(100, 10, False), (10, 100, True)])
def test_headroom_uses_build_volume_before_directory_exists(
        tmp_path, monkeypatch, root_free, build_free, allowed):
    source = tmp_path / 'source'
    source.mkdir()
    volume = tmp_path / 'build-volume'
    volume.mkdir()
    build = volume / 'not-created' / 'build'
    usage = shutil.disk_usage(tmp_path)
    monkeypatch.setattr(shutil, 'disk_usage', lambda path: usage._replace(
        free=build_free if Path(path) == volume else root_free))
    if allowed:
        assert workspace.check(source, min_free_bytes=50, build_directory=build) == (0, 100)
    else:
        with pytest.raises(RuntimeError, match='free space'):
            workspace.check(source, min_free_bytes=50, build_directory=build)


def test_status_reports_build_volume_headroom(tmp_path, monkeypatch, capsys):
    source = tmp_path / 'source'
    source.mkdir()
    volume = tmp_path / 'build-volume'
    volume.mkdir()
    usage = shutil.disk_usage(tmp_path)
    monkeypatch.setattr(shutil, 'disk_usage', lambda path: usage._replace(
        free=60 * workspace.GIB if Path(path) == volume else workspace.GIB))
    monkeypatch.setattr('sys.argv', ['workspace.py', 'status', '--root', str(source),
                                   '--build-directory', str(volume / 'new')])
    workspace.main()
    assert 'free space: 60.0 GiB' in capsys.readouterr().out


@pytest.mark.parametrize('github_actions,allowed', [('true', True), ('false', False)])
def test_disposable_ci_accepts_headroom_that_development_rejects(
        tmp_path, monkeypatch, github_actions, allowed):
    monkeypatch.setenv('GITHUB_ACTIONS', github_actions)
    isolated = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(isolated)
    usage = shutil.disk_usage(tmp_path)
    monkeypatch.setattr(shutil, 'disk_usage', lambda _: usage._replace(free=6 * workspace.GIB))
    if allowed:
        isolated.check(tmp_path)
    else:
        with pytest.raises(RuntimeError, match='free space'):
            isolated.check(tmp_path)
