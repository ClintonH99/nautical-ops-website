import io

path = "/Users/clintonhandford/Desktop/nautical-ops/yachy-app/src/screens/HomeScreen.tsx"

with io.open(path, "r", encoding="utf-8") as f:
    src = f.read()

# The exact empty header block (accent bar only) from the current file
old = """                <View style={styles.tripsCalendarHeader}>
  
                  <View
                    style={[styles.tripsCalendarAccent, { backgroundColor: CALENDAR_ACCENT }]}
                  />
                </View>"""

# Replacement: same header, with the Trips / Yard Period toggle row inserted above the accent bar
new = """                <View style={styles.tripsCalendarHeader}>
                  <View style={styles.calendarModeRow}>
                    <TouchableOpacity
                      style={[
                        styles.calendarModeBtn,
                        {
                          borderColor:
                            calendarMode === 'trips' ? CALENDAR_ACCENT : themeColors.surfaceAlt,
                          backgroundColor: themeColors.surface,
                        },
                      ]}
                      onPress={() => setCalendarMode('trips')}
                      activeOpacity={0.8}
                    >
                      <Text
                        style={[
                          styles.calendarModeBtnText,
                          {
                            color:
                              calendarMode === 'trips' ? CALENDAR_ACCENT : themeColors.textSecondary,
                          },
                        ]}
                      >
                        Trips
                      </Text>
                    </TouchableOpacity>
                    <TouchableOpacity
                      style={[
                        styles.calendarModeBtn,
                        {
                          borderColor:
                            calendarMode === 'yardPeriod' ? CALENDAR_ACCENT : themeColors.surfaceAlt,
                          backgroundColor: themeColors.surface,
                        },
                      ]}
                      onPress={() => setCalendarMode('yardPeriod')}
                      activeOpacity={0.8}
                    >
                      <Text
                        style={[
                          styles.calendarModeBtnText,
                          {
                            color:
                              calendarMode === 'yardPeriod'
                                ? CALENDAR_ACCENT
                                : themeColors.textSecondary,
                          },
                        ]}
                      >
                        Yard Period
                      </Text>
                    </TouchableOpacity>
                  </View>
                  <View
                    style={[styles.tripsCalendarAccent, { backgroundColor: CALENDAR_ACCENT }]}
                  />
                </View>"""

count = src.count(old)
if count != 1:
    print("ABORT: expected exactly 1 match, found %d. No changes made." % count)
    raise SystemExit(1)

src = src.replace(old, new)

with io.open(path, "w", encoding="utf-8") as f:
    f.write(src)

print("SUCCESS: toggle row inserted.")
