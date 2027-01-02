---
name: recipe-manager
description: USE THIS FIRST for any recipe work. Covers recipe creation (formatting ingredients, writing methods, setting measurements and timing) and recipe organization (categorizing, tagging, managing sources). Use when user asks to create, format, finalize, write, organize, or categorize recipes.
metadata:
  hermes:
    tags:
    - recipes
    - cooking
---

# Recipe Manager

A comprehensive system for writing, formatting, and organizing recipes.

| Job | Where |
|---|---|
| Write, format or finalize a recipe | Below |
| Record its source, pick a folder, choose tags | `references/organizing.md` |

Crouton is the single source of truth for every recipe. Paperless and Obsidian only keep source documents and research.

---

## Recipe Writing & Formatting

### Use Cases for This Section

This section serves two purposes:

1. **Reference guide** - Best practices for formatting ingredients and writing recipes
2. **Recipe documentation** - Standard format for writing/creating recipes, whether dictating, typing, or providing partial information

**The format below is designed to work with Crouton's import system.**

### Recipe Documentation Format

When writing or creating a recipe, follow this structure for Crouton's "From Text" import:

```
## [Recipe Name]

Serves: [number]
Prep Time: [time]
Cook Time: [time]

Ingredients:

[Section Name 1]
[ingredient 1] (parentheses can include notes)
[ingredient 2]

[Section Name 2]
[ingredient 3]
...

Steps:


[Section Name 1]

[instruction 1]

[instruction 2]

[instruction 3]


[Section Name 2]

[instruction 4]

[instruction 5]

[instruction 6]

Notes:

[observations, tips, variations]
```

**Crouton field constraints:**

**Serves:**
- Must be a **whole number only**
- If given a range (e.g., "serves 4-6"), use the minimum number
- Add full range to Notes section: `Serves 4-6 people`
- For detailed yield info (e.g., "2 tacos per person"), put the number in Serves, put the detail in Notes

**Prep Time / Cook Time:**
- Must be **fixed time values only** (e.g., "25 min", "1 hr")
- Represent active work time, not rest/marinating/passive time
- If additional time is mentioned (overnight rest, marinating, cooling), add to Notes section
- Examples:
  - Dictated: "20 minutes prep plus overnight rest"
  - Format: `Prep Time: 20 min` + Note: `Requires overnight rest before cooking`

**Mapping professional terminology to Crouton fields:**
- **Active Time** (hands-on work) → approximates to **Prep Time**
- **Total Time** (including passive time like rising, marinating, resting) → does not map directly; put Cook Time for actual cooking, and add passive time details to Notes
- When in doubt, defer extra timing information to Notes

**Critical formatting rules for Crouton import:**

**Ingredients section:**
- Start with `Ingredients:` header
- Can include section names to organize ingredients (e.g., "For the Sauce", "For the Filling")
- Section name on its own line, then ingredients below
- Blank line between sections
- Ingredients can have notes in parentheses (see "What Can Go in Ingredient Parentheses" below)
- Example:
  ```
  Ingredients:
  
  For the Chiles
  6 chiles guajillo
  6 chiles ancho (dried)
  4 chipotles en adobo
  
  For the Seeds
  ¼ cup walnuts (al gusto)
  ¼ cup pepitas (al gusto)
  ¼ cup almonds (al gusto)
  ```

**Instructions/Steps section:**
- Start with `Steps:` header
- **NO bullets, NO numbers** - just plain text
- **Blank line after each instruction** (two newlines total)
- **DOUBLE blank lines before each section name** (three newlines total)
- Example:
  ```
  Steps:
  
  
  For the Chiles
  
  Remove stems and seeds from chiles.
  
  Heat oil in pan and fry chiles lightly.
  
  Place in bowl with hot broth to soak.
  
  
  For the Spices
  
  Toast sesame seeds until golden.
  
  Toast cumin and cinnamon briefly.
  ```

**Import workflow:**
1. Paste formatted text into Crouton → Plus icon → "From Text"
2. After import, go to Bulk Edit for ingredients → paste ingredient section
3. Go to Bulk Edit for method/instructions → paste Steps section
4. Sections will then appear properly organized

---

### Capturing Recipe Context

Recipes often come with more than just ingredients and steps — intros, descriptions, backstories, author tips, substitutions, and recommendations. Whether dictating your own recipe, processing one from a website, or working from an image, extract this surrounding context and place it where it's useful.

**What to look for:**
- Ingredient-specific tips ("use fresh-squeezed orange juice, not bottled")
- Brand recommendations ("I prefer Diamond Crystal kosher salt here")
- Substitution options
- Technique notes or warnings ("don't skip the resting step")
- Serving suggestions or pairings
- Personal observations or lessons learned

**Three places to distribute contextual information:**

**1. Ingredient parentheses** — tips specific to a single ingredient:
- `1 cup orange juice (fresh-squeezed preferred)`
- `½ cup sour cream (or Mexican crema)`
- `1 tbsp fish sauce (Red Boat recommended)`
- `2 lbs chicken thighs (bone-in works best here)`

**2. Steps** — technique tips that belong in the flow of cooking:
- Weave process-specific advice directly into the relevant instruction
- Example: Instead of a generic "sauté onions," include the tip: "Sauté onions over medium heat until deeply golden, about 15 minutes — don't rush this step, the flavor depends on it"

**3. Notes section** — the catch-all for everything else (see "Notes Section Usage" below for full list)

---

### Recipe Writing Standards

The following standards are adapted from professional kitchens and publications (*Bon Appétit*, *Food52*, *NYT Cooking*) for personal use to ensure reliable, repeatable recipes.

#### Recipe Title & Description

**Title:**
- Be descriptive and specific
- Avoid vague names: use "Red Wine Braised Beef Stew" not "Grandma's Stew"

**Headnote (optional 2-3 sentences):**
- What the dish is and what to expect (texture, flavor)
- Any crucial context (e.g., "Dough needs to rest overnight, plan ahead")
- *Note: Crouton doesn't currently support a description field. Place headnote content in the Notes section until this is added.*

#### Yield & Timing Precision

**Yield:**
- Be specific: "Serves 4 (2 tacos per person)" or "Makes 12 muffins"
- *For Crouton: Put just the number in Serves field, put the detail in Notes*
  - Example: Serves field = `4`, Notes = `Serves 4 (2 tacos per person)`

**Time breakdown (professional standard):**
- **Active Time:** Hands-on work (chopping, stirring, assembling)
- **Total Time:** Including passive time (rising, marinating, baking, resting)
- *For Crouton: Map Active Time → Prep Time, cooking duration → Cook Time, and add any passive/resting time to Notes*

### Ingredient Formatting

#### What Can Go in Ingredient Parentheses

Parentheses in ingredient lines are flexible. Use them for:

- **Weight/count conversions:** `2 medium russet potatoes (about 500g total)`
- **Volume equivalents:** `250g all-purpose flour (about 2 cups)`
- **Prep state clarifications:** `1 lb chicken thighs (boneless, skinless)`
- **Substitutions for that ingredient:** `½ cup sour cream (or Mexican crema)`
- **Brand recommendations:** `1 tbsp fish sauce (Red Boat recommended)`
- **Freshness/quality notes:** `1 cup orange juice (fresh-squeezed preferred)`
- **Flexible quantities:** `¼ cup pepitas (al gusto)`
- **Brief tips:** `2 lbs brisket (fat cap on for better moisture)`

Keep parenthetical notes concise. If the note is longer or applies to multiple ingredients, put it in the Notes section instead.

#### Measurement Best Practices

Professional recipe developers recommend using **both weight and count measurements** strategically to balance precision with practical usability.

**The Hybrid Approach (Professional Standard):**

**For whole produce/vegetables:**
- Format: `2 medium russet potatoes (about 250g each)` or `500g russet potatoes (about 2 medium)`
- **Count first** for shopping guidance
- **Weight in parentheses** for cooking precision

**For baking ingredients:**
- Format: `250g all-purpose flour (about 2 cups)` or `2 cups (250g) all-purpose flour`
- **Weight first** for precision (density variations matter in baking)
- Volume as secondary reference for those without scales

**When to Prioritize Weight (Grams):**
- Baking ingredients where precision matters (flour, sugar, butter)
- Scaling recipes up or down
- Ingredients with density variations (shredded cheese, chopped nuts, packed brown sugar)
- Personal consistency — weight ensures you can recreate your own recipes reliably

**When Count/Volume Works Better:**
- Whole produce where shopping is easier with count ("2 carrots" vs estimating 300g at store)
- Recipes where precision matters less (a few extra grams of onion won't hurt most savory dishes)
- Common sense ingredients (experienced cooks understand "1 medium onion" flexes based on availability)

**Small quantities:**
- Keep amounts under 1 tablespoon in volume measurements
- Most home scales aren't sensitive enough below 5-10g

**Prep state clarity:**
- `250g cauliflower florets` (weight after trimming)
- `1 small cauliflower (250g), cut into florets` (weight before prep)
- Be explicit about whether weight is before or after prep

---

#### The "Comma Rule" for Ingredients

Critical for measurement accuracy:

- **"1 cup walnuts, chopped"** → Measure whole walnuts first, *then* chop
- **"1 cup chopped walnuts"** → Chop first, *then* measure the chopped result

**State of ingredient:**
- Specify before cooking: "unsalted butter, melted" or "eggs, room temperature"

#### Ingredient List Organization

- **Chronological order:** List in order of use in instructions
- **Sub-headers:** Use sections for distinct components (e.g., "For the Dressing", "For the Salad", "For the Marinade")
- **Divided ingredients:** Note in list (e.g., "1 cup sugar, divided") and specify amount in instructions

#### Method/Instructions Best Practices

**Structure:**
- Steps with imperative verbs
- Action verbs first: "Whisk", "Sauté", "Fold"

**Sensory cues (critical):**
- Never rely on time alone
- Always pair time with visual/sensory indicator
- ❌ Incorrect: "Cook for 5 minutes"
- ✅ Correct: "Cook until onions are translucent and soft, about 5 minutes"

**Specificity:**
- Include heat level and vessel size
- ✅ "Heat oil in a 12-inch skillet over medium-high heat"
- ❌ "Heat oil in a pan"

**Doneness indicators:**
- Visual cues: "golden brown", "bubbling vigorously", "set around edges"
- Texture cues: "tender when pierced with fork", "springs back when touched"
- **Temperature when critical: "165°F internal temperature"**

**Internal temperature best practice (Combustion Inc Predictive Thermometer integration):**

Always include target internal temperatures for proteins and baked goods when relevant. This is both a food safety best practice and enables Crouton's integration with the Combustion Inc predictive thermometer.

When to include internal temps:
- **All proteins:** Chicken, beef, pork, fish, etc.
- **Baked goods:** Bread, cakes when precision matters
- **Any dish where doneness is temperature-critical**

**Format in instructions:**
- ✅ "Roast until chicken reaches an internal temperature of 165°F, about 45-50 minutes"
- ✅ "Grill steak to an internal temperature of 135°F for medium-rare, 8-10 minutes"
- ✅ "Bake until internal temperature reaches 190°F and crust is golden, 35-40 minutes"

**Why this matters:**
1. **Food safety:** Ensures proteins reach safe temperatures
2. **Consistency:** Removes guesswork, makes recipes repeatable
3. **Crouton integration:** Target temps in steps can be set directly on the predictive thermometer from within Crouton
4. **Professional standard:** Temperature is the most reliable doneness indicator

**Combustion Inc Predictive Thermometer workflow:**
When target temps are mentioned in recipe steps, Crouton allows you to set the thermometer's target directly from that step, enabling hands-free monitoring and notifications when food reaches target temperature.

---

### Notes Section Usage

The Notes section is the catch-all for valuable information that doesn't fit in ingredients or steps. Use it for:

**From Crouton field constraints:**
- Serving range if applicable (e.g., "Serves 4-6 people")
- Detailed yield info (e.g., "2 tacos per person")
- Rest/marinating/passive time requirements
- Headnote/description content (until Crouton adds a description field)

**From recipe context (intros, backstories, author tips):**
- Substitutions affecting multiple ingredients: "Greek yogurt can replace sour cream throughout"
- Technique insights: "Letting the dough rest overnight develops better flavor"
- Equipment notes: "Cast iron works better than stainless here"
- Personal observations: "I found the original recipe too salty — reduced by half"
- Serving suggestions or pairings

**General recipe information:**
- **Storage:** How long it keeps, freezing instructions
- **Make-ahead:** What can be prepped in advance
- **Variations:** Optional additions or changes
- **Troubleshooting:** Common issues and solutions

---

## Recipe Organization

Before filing, categorizing or tagging a recipe, read `references/organizing.md`. It has the five source patterns, the folder rules, the tag system with its colors, the output format and worked examples. Two rules catch most mistakes: **Basics** is for things made to use in another recipe, and tags are optional when the folder is enough.
