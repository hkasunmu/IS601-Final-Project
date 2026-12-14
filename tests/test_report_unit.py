"""Unit tests for the advanced reporting feature."""
from types import SimpleNamespace
from app.reports import build_report


def calc(a, b, op, result):
    return SimpleNamespace(a=a, b=b, type=op, result=result)


def test_empty_report():
    report = build_report([])
    assert report.total_calculations == 0
    assert report.average_result is None
    assert report.most_used_operation is None
    assert report.operation_counts == {"Add": 0, "Sub": 0, "Multiply": 0, "Divide": 0}


def test_report_totals_averages_and_counts():
    report = build_report([
        calc(10, 5, "Add", 15),
        calc(20, 5, "Sub", 15),
        calc(8, 2, "Add", 10),
    ])
    assert report.total_calculations == 3
    assert report.average_first_operand == 12.67
    assert report.average_second_operand == 4
    assert report.average_result == 13.33
    assert report.operation_counts["Add"] == 2
    assert report.operation_counts["Sub"] == 1
    assert report.most_used_operation == "Add"


def test_report_with_null_results():
    report = build_report([calc(1, 1, "Add", None)])
    assert report.total_calculations == 1
    assert report.average_result is None
