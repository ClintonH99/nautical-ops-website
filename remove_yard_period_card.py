import io

path = "/Users/clintonhandford/Desktop/nautical-ops/yachy-app/src/screens/UpcomingTripsScreen.tsx"

with io.open(path, "r", encoding="utf-8") as f:
    src = f.read()

old = """        <View
          style={[
            styles.optionCard,
            { backgroundColor: themeColors.surface, borderLeftColor: c.yardPeriod },
          ]}
        >
          <TouchableOpacity
            style={styles.optionCardMain}
            onPress={() => navigation.navigate('YardPeriodTrips')}
            activeOpacity={0.8}
          >
            <Text style={styles.optionEmoji}>🔧</Text>
            <Text style={[styles.optionTitle, { color: themeColors.textPrimary }]}>
              Yard Period
            </Text>
            <Text style={[styles.optionSubtitle, { color: themeColors.textSecondary }]}>
              Yard / maintenance
            </Text>
          </TouchableOpacity>
          <TouchableOpacity
            style={styles.visibilityBtn}           onPress={() => toggleVisible('YARD_PERIOD')}
          >
            <Text
              style={[
                styles.visibilityBtnText,
                !visibleTypes.YARD_PERIOD && styles.visibilityBtnTextDim,
              ]}
            >
              {visibleTypes.YARD_PERIOD ? 'Hide' : 'Show'}
            </Text>
          </TouchableOpacity>
        </View>
"""

count = src.count(old)
if count != 1:
    print("ABORT: expected exactly 1 match, found %d. No changes made." % count)
    raise SystemExit(1)

src = src.replace(old, "")

with io.open(path, "w", encoding="utf-8") as f:
    f.write(src)

print("SUCCESS: Yard Period card removed from UpcomingTripsScreen.")
