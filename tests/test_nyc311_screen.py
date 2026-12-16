import duckdb

from cases.nyc311.screen import measure, ranked


def test_screen():
    with duckdb.connect() as db:
        db.execute("""CREATE VIEW records AS SELECT '2025-01-02' created_date,
                   'Closed' AS status, * FROM (VALUES
                   ('A','2025-01-03'), ('A','2025-01-09'), ('A','2025-01-09 00:00:01'),
                   ('A','2025-02-01'), ('B',NULL), ('B','bad'), ('B','2025-01-01'),
                   ('B','2027-01-02')) t(agency, closed_date)""")
        result = measure(db, ("agency",))
        assert result == {("A",): (4, 3, 2, 0, 0, 0, 2, 0), ("B",): (4, 4, 4, 4, 1, 3, 0, 1)}
        assert ranked(result, 0) == [("A",), ("B",)]
        assert ranked(result, 2) == [("B",), ("A",)]
