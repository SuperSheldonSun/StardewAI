"""Run with python -m unittest discover -s tests -p test_planner.py."""

import unittest

from src.planner.crop_planner import CropPlanner


class WikiFixture:
    def __init__(self, growth="7 days, then 7 days regrowth", price="10g", season="Spring"):
        self.rows = [["Growth:", growth], ["Seed Price", price], ["Seasons", season]]

    def search(self, query, n_results):
        return [{"metadata": {"title": "Example", "table": {"rows": self.rows}},
                 "content": "Each plant yields 1."}]


class PlanTest(unittest.TestCase):
    def plan(self, fixture, count=10):
        return CropPlanner(fixture).plan_crop_farming("Example", count, "spring")

    def test_regrowth_stops_on_day_28(self):
        # Planted day 1, harvested on days 8, 15, 22. Day 29 is too late.
        plan = self.plan(WikiFixture())
        for expected in ["3 harvests", "4 individual tiles", "40g"]:
            self.assertIn(expected, plan)

    def test_last_possible_harvest(self):
        self.assertIn("10 individual tiles", self.plan(WikiFixture("27 days")))
        self.assertIn("Cannot plan", self.plan(WikiFixture("28 days")))

    def test_unknown_prices(self):
        for price in ["N/A", "Not sold", "unknown", "", "https://example.org/10.png"]:
            self.assertIn("Could not find", self.plan(WikiFixture(price=price)))
        self.assertIn("Approximately 0g", self.plan(WikiFixture(price="Free")))
        fixture = WikiFixture()
        fixture.rows[1] = ["Sell Price", "80g"]
        self.assertIn("Could not find", self.plan(fixture))

    def test_season_and_target(self):
        self.assertIn("does not grow", self.plan(WikiFixture(season="Winter")))
        self.assertIn("Could not verify", self.plan(WikiFixture(season="")))
        self.assertIn("positive", self.plan(WikiFixture(), 0))
