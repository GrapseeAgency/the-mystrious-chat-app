"""Shared time-lapse source dates for the garden views and film assembly."""
WALL_DATES=(1,22,49,81,104,127,217,337,442,510,533,547,652,757,816,843,862,921,949,967,1072,1177,1282,1327,
            1382,1393,1403,1419,1456,1522,1567,1623,1646,1702)
WALL_STILLS=(22,104,217,533,547,843,949,967,1327,1382,1403,1456,1522,1567,1623,1646,1702)
# The first sample batch is directly exposed at its film size. Later samples
# can reuse a previously captured, higher resolution view of that exact date.
REUSE_AFTER=7
