from django.db import models


class ItemLifecycle(models.TextChoices):
    OWNED = (
        "OWN",
        "Owned",
    )
    DONATED = (
        "DON",
        "Donated",
    )
    SOLD = "SOLD", "Sold"


class ApparelListingLifecycle(models.TextChoices):
    DRAFT = "DRAFT", "Draft"
    LISTED = "LISTED", "Listed"
    SOLD = "SOLD", "Sold"
    WITHDRAWN = "WITHDRAWN", "Withdrawn"


class Gender(models.TextChoices):
    MENS = ("MENS", "Men's")
    WOMENS = ("WOMENS", "Women's")
    UNISEX = ("UNISEX", "Unisex")
    KIDS = ("KIDS", "Kids")


class Size(models.TextChoices):
    XS = ("XS", "Xtra small")
    SM = ("SM", "Small")
    MD = ("MD", "Medium")
    LG = ("LG", "Large")
