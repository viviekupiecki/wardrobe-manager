from django.db import models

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
