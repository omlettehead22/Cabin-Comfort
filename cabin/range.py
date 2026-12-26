"""Driving range once climate power is taken off."""


def miles(battery_wh, drive_wh_per_mile, climate_w, mph):
    return battery_wh / (drive_wh_per_mile + climate_w / mph)
