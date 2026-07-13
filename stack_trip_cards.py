import io

path = "/Users/clintonhandford/Desktop/nautical-ops/yachy-app/src/screens/UpcomingTripsScreen.tsx"

with io.open(path, "r", encoding="utf-8") as f:
    src = f.read()

old = """  optionsRow: {
    flexDirection: 'row',
    gap: SPACING.md,
  },"""

new = """  optionsRow: {
    flexDirection: 'column',
    gap: SPACING.md,
  },"""

count = src.count(old)
if count != 1:
    print("ABORT: expected exactly 1 match, found %d. No changes made." % count)
    raise SystemExit(1)

src = src.replace(old, new)

with io.open(path, "w", encoding="utf-8") as f:
    f.write(src)

print("SUCCESS: option cards now stack vertically.")
