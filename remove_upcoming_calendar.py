import io

path = "/Users/clintonhandford/Desktop/nautical-ops/yachy-app/src/screens/UpcomingTripsScreen.tsx"

with io.open(path, "r", encoding="utf-8") as f:
    src = f.read()

old = """      <Text
        style={[styles.sectionTitle, { color: themeColors.isDark ? COLORS.white : COLORS.primary }]}
      >
        Calendar
      </Text>
      <View style={[styles.calendarCard, { backgroundColor: themeColors.surface }]}>
        {loading ? (
          <LoadingSpinner />
        ) : (
          <Calendar
            current={new Date().toISOString().slice(0, 10)}
            markedDates={markedDates}
            markingType="period"
            theme={calendarTheme}
            onMonthChange={() => {}}
            hideExtraDays
            hideArrows={false}
          />
        )}
        <View style={styles.legend}>
          {visibleTypes.GUEST && (
            <View style={styles.legendRow}>
              <View style={[styles.legendDot, { backgroundColor: c.guest }]} />
              <Text style={[styles.legendText, { color: themeColors.textSecondary }]}>Guest</Text>
            </View>
          )}
          {visibleTypes.BOSS && (
            <View style={styles.legendRow}>
              <View style={[styles.legendDot, { backgroundColor: c.boss }]} />
              <Text style={[styles.legendText, { color: themeColors.textSecondary }]}>Boss</Text>
            </View>
          )}
          {visibleTypes.DELIVERY && (
            <View style={styles.legendRow}>
              <View style={[styles.legendDot, { backgroundColor: c.delivery }]} />
              <Text style={[styles.legendText, { color: themeColors.textSecondary }]}>
                Delivery
              </Text>
            </View>
          )}
          {visibleTypes.YARD_PERIOD && (
            <View style={styles.legendRow}>
              <View style={[styles.legendDot, { backgroundColor: c.yardPeriod }]} />
              <Text style={[styles.legendText, { color: themeColors.textSecondary }]}>Yard</Text>
            </View>
          )}
        </View>
      </View>
"""

count = src.count(old)
if count != 1:
    print("ABORT: expected exactly 1 match, found %d. No changes made." % count)
    raise SystemExit(1)

src = src.replace(old, "")

with io.open(path, "w", encoding="utf-8") as f:
    f.write(src)

print("SUCCESS: calendar and legend removed from UpcomingTripsScreen.")
