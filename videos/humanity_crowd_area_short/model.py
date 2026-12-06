"""Rounded mid-2026 population projection. Illustrative tight standing density."""
from math import sqrt
PEOPLE=8_300_000_000
FOOTPRINT=.25
STAGES=(1,100,10_000,1_000_000,100_000_000,PEOPLE)
def area(n):return n*FOOTPRINT
def side(n):return sqrt(area(n))
assert [side(n) for n in STAGES[:-1]]==[.5,5,50,500,5000]
assert area(PEOPLE)/1e6==2075
assert 45.5<side(PEOPLE)/1000<45.6
MARATHON_KM=42.195
