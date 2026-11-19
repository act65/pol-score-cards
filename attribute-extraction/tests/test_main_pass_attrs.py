"""The main window pass must keep measuring with the instrument it started with.

overnight_run's `windows` stage once passed no --attrs and inherited whatever
attributes.EXTRACTED_IN_WINDOWS held. When Acuity and Calibration were
registered that set grew from six to eight, so resuming the stage to extend the
term would have scored the new windows with a bigger prompt (lower per-attribute
yield) and written duplicate Acuity/Calibration rows into the main file.
"""
import attributes
import overnight_run as o

ORIGINAL_SIX = {"civility", "divination", "focus", "rigor", "specificity", "veracity"}


def test_main_pass_is_pinned_to_the_original_six():
    assert set(o.MAIN_ATTRS.split(",")) == ORIGINAL_SIX


def test_solo_attributes_stay_out_of_the_main_pass():
    main = set(o.MAIN_ATTRS.split(","))
    assert "acuity" not in main and "calibration" not in main


def test_pinned_attributes_are_all_registered():
    assert set(o.MAIN_ATTRS.split(",")) <= set(attributes.BY_ID)
