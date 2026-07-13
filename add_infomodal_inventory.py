import io

path = "/Users/clintonhandford/Desktop/nautical-ops/yachy-app/src/screens/InventoryScreen.tsx"

with io.open(path, "r", encoding="utf-8") as f:
    src = f.read()

edits = []

# 1. Add useLayoutEffect to the React import
edits.append((
    "import React, { useState, useCallback } from 'react';",
    "import React, { useState, useCallback, useLayoutEffect } from 'react';",
))

# 2. Add the InfoModal import after the components import
edits.append((
    "import { Button, Input, ButtonTagCard, ButtonTagRow } from '../components';",
    "import { Button, Input, ButtonTagCard, ButtonTagRow } from '../components';\n"
    "import { InfoModal } from '../components/InfoModal';",
))

# 3. Insert the header-button effect right after the component opens
edits.append((
    "export const InventoryScreen = ({ navigation }: any) => {\n"
    "  const themeColors = useThemeColors();",

    "export const InventoryScreen = ({ navigation }: any) => {\n"
    "  const themeColors = useThemeColors();\n"
    "  useLayoutEffect(() => {\n"
    "    navigation.setOptions({\n"
    "      headerRight: () => (\n"
    "        <InfoModal\n"
    "          screenKey=\"inventory\"\n"
    "          autoShow={false}\n"
    "          content={{\n"
    "            title: 'Inventory',\n"
    "            description: 'Track stock and supplies across departments.',\n"
    "            features: [\n"
    "              'Create inventory items with quantities and locations',\n"
    "              'Filter items by department',\n"
    "              'Search across titles, descriptions, and locations',\n"
    "              'Select items and export to PDF',\n"
    "            ],\n"
    "          }}\n"
    "        />\n"
    "      ),\n"
    "    });\n"
    "  }, [navigation]);",
))

# Verify every edit matches exactly once BEFORE writing anything
for i, (old, _new) in enumerate(edits, 1):
    c = src.count(old)
    if c != 1:
        print("ABORT: edit %d expected 1 match, found %d. No changes made." % (i, c))
        raise SystemExit(1)

for old, new in edits:
    src = src.replace(old, new)

with io.open(path, "w", encoding="utf-8") as f:
    f.write(src)

print("SUCCESS: InfoModal added to InventoryScreen header.")
