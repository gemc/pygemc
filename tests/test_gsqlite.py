import sqlite3
from types import SimpleNamespace

import pytest

from pygemc import GMaterial, GMirror
from pygemc.api.gconfiguration import GConfiguration, get_arguments
from pygemc.api.gsqlite import (
    _build_where_clause,
    create_sqlite_database,
    show_volumes_from_database,
)
from pygemc.api.gvolume import _OPTIONAL_GEOMETRY_FIELDS, GVolume


def _args(**overrides):
    defaults = {
        "ef": None,
        "vf": None,
        "sf": None,
        "rf": None,
    }
    defaults.update(overrides)
    return SimpleNamespace(**defaults)


def _geometry_database():
    db = sqlite3.connect(":memory:")
    db.execute(
        """CREATE TABLE geometry (
            id integer primary key,
            experiment text,
            variation text,
            system text,
            run integer,
            name text
        )"""
    )
    db.executemany(
        """INSERT INTO geometry (experiment, variation, system, run, name)
           VALUES (?, ?, ?, ?, ?)""",
        [
            ("expA", "default", "dc", 1, "row_one"),
            ("expB", "default", "dc", 1, "row_two"),
            ("quote'exp", "default", "dc", 1, "quoted_row"),
        ],
    )
    return db


def test_gsqlite_filter_returns_matching_row(capsys):
    where_clause, params = _build_where_clause(_args(ef="expA"))

    show_volumes_from_database(_geometry_database(), "name", where_clause, params)

    output = capsys.readouterr().out
    assert "row_one" in output
    assert "row_two" not in output
    assert "quoted_row" not in output


def test_gsqlite_filter_treats_quote_as_literal(capsys):
    where_clause, params = _build_where_clause(_args(ef="quote'exp"))

    show_volumes_from_database(_geometry_database(), "name", where_clause, params)

    output = capsys.readouterr().out
    assert "quoted_row" in output
    assert "row_one" not in output
    assert "row_two" not in output


def test_gsqlite_filter_treats_injection_as_literal(capsys):
    where_clause, params = _build_where_clause(_args(ef="' OR '1'='1"))

    show_volumes_from_database(_geometry_database(), "name", where_clause, params)

    output = capsys.readouterr().out
    assert "row_one" not in output
    assert "row_two" not in output
    assert "quoted_row" not in output


def test_gsqlite_unknown_what_column_is_rejected():
    where_clause, params = _build_where_clause(_args())

    with pytest.raises(SystemExit):
        show_volumes_from_database(_geometry_database(), "name, missing_column", where_clause, params)


def test_sqlite_geometry_serializes_optional_fields_as_sql_null():
    database = sqlite3.connect(":memory:")
    create_sqlite_database(database)
    configuration = SimpleNamespace(
        factory="sqlite",
        sqlitedb=database,
        experiment="optional-boundary-test",
        system="test",
        variation="default",
        runno=1,
        nvolumes=0,
        use_pyvista=False,
    )
    volume = GVolume("optional_box")
    volume.make_box(1, 2, 3)
    volume.material = "G4_AIR"

    for field, unset_alias in zip(
        _OPTIONAL_GEOMETRY_FIELDS,
        (" none ", "", "~", "no", " null ", "not provided"),
    ):
        setattr(volume, field, unset_alias)

    volume.publish(configuration)

    columns = ", ".join(_OPTIONAL_GEOMETRY_FIELDS)
    stored_values = database.execute(
        f"SELECT {columns} FROM geometry WHERE name = ?", (volume.name,)
    ).fetchone()
    assert stored_values == (None,) * len(_OPTIONAL_GEOMETRY_FIELDS)
    geometry_columns = {
        row[1] for row in database.execute("PRAGMA table_info(geometry)").fetchall()
    }
    assert "_value_formatter" not in geometry_columns
    database.close()


def _export_configuration(path, experiment):
    return GConfiguration(experiment, "detector", args=get_arguments(["-sql", str(path)]))


def _publish_bank(configuration, bank, name):
    if bank == "geometry":
        item = GVolume(name)
        item.make_box(1, 1, 1)
        item.material = "G4_AIR"
    elif bank == "materials":
        item = GMaterial(name)
        item.density = 1.0
        item.addNAtoms("C", 1)
        item.addNAtoms("H", 1)
    else:
        item = GMirror(name)
        item.type = "dielectric_dielectric"
        item.finish = "polished"
        item.model = "unified"
        item.border = "box world"
        item.matOptProps = "glass"
    item.publish(configuration)


@pytest.mark.parametrize("bank", ["geometry", "materials", "mirrors"])
def test_sqlite_exports_have_independent_replacement_state(tmp_path, bank):
    first_path = tmp_path / "first.db"
    second_path = tmp_path / "second.db"
    experiment = tmp_path.name
    seed = _export_configuration(second_path, f"{experiment}-seed")
    _publish_bank(seed, bank, "stale")
    seed.sqlitedb.execute(f"UPDATE {bank} SET experiment=?", (experiment,))
    seed.sqlitedb.commit()
    seed.sqlitedb.close()

    first = _export_configuration(first_path, experiment)
    second = _export_configuration(second_path, experiment)
    _publish_bank(first, bank, "first")
    _publish_bank(second, bank, "new")
    assert second.sqlitedb.execute(f"SELECT name FROM {bank}").fetchall() == [("new",)]

    second.runno = 2
    _publish_bank(second, bank, "other_run")
    second.runno = 1
    _publish_bank(second, bank, "also_new")
    assert second.sqlitedb.execute(f"SELECT run, name FROM {bank} ORDER BY id").fetchall() == [
        (1, "new"), (2, "other_run"), (1, "also_new"),
    ]
    new_export = _export_configuration(second_path, experiment)
    _publish_bank(new_export, bank, "next_export")
    assert new_export.sqlitedb.execute(f"SELECT run, name FROM {bank} ORDER BY id").fetchall() == [
        (2, "other_run"), (1, "next_export"),
    ]
    first.sqlitedb.close()
    second.sqlitedb.close()
    new_export.sqlitedb.close()


def test_sqlite_failed_first_insert_preserves_previous_geometry(tmp_path):
    path = tmp_path / "gemc.db"
    experiment = tmp_path.name
    seed = _export_configuration(path, f"{experiment}-seed")
    _publish_bank(seed, "geometry", "previous")
    seed.sqlitedb.execute("UPDATE geometry SET experiment=?", (experiment,))
    seed.sqlitedb.execute(
        """CREATE TRIGGER reject_volume BEFORE INSERT ON geometry
        WHEN new.name='rejected' BEGIN SELECT RAISE(ABORT, 'insertion failed'); END"""
    )
    seed.sqlitedb.commit()
    seed.sqlitedb.close()

    configuration = _export_configuration(path, experiment)
    with pytest.raises(sqlite3.IntegrityError, match="insertion failed"):
        _publish_bank(configuration, "geometry", "rejected")
    assert configuration.sqlitedb.execute("SELECT name FROM geometry").fetchall() == [("previous",)]

    _publish_bank(configuration, "geometry", "replacement")
    assert configuration.sqlitedb.execute("SELECT name FROM geometry").fetchall() == [("replacement",)]
    configuration.sqlitedb.close()


def test_sqlite_reopening_storage_starts_new_export(tmp_path):
    path = tmp_path / "gemc.db"
    configuration = _export_configuration(path, tmp_path.name)
    _publish_bank(configuration, "geometry", "previous")
    configuration.sqlitedb.close()

    configuration.initialize_storage()
    _publish_bank(configuration, "geometry", "replacement")
    assert configuration.sqlitedb.execute("SELECT name FROM geometry").fetchall() == [("replacement",)]
    configuration.sqlitedb.close()
