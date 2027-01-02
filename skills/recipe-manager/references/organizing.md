# Organizing Recipes

Read this to decide where a finished recipe goes: its source record, folder and tags in Crouton.

## Current implementation: Crouton

**Crouton = Single source of truth for ALL recipes**

The recipe itself always lives in Crouton, regardless of source. External systems (Paperless, Obsidian) are only for preserving source materials and research, never the recipe itself.

## Contents

- [Recipe Source Patterns](#recipe-source-patterns)
- [Quick Reference: Where to Find Source Info](#quick-reference-where-to-find-source-info)
- [Archive System Roles](#archive-system-roles)
- [Folder Structure](#folder-structure)
- [Folder Decision Logic](#folder-decision-logic)
- [Tag System](#tag-system)
- [Tag Application Rules](#tag-application-rules)
- [Output Format](#output-format)
- [Examples](#examples)

### Recipe Source Patterns

Every recipe follows ONE of these five patterns:

**Pattern 1: Web source**
- Recipe found online
- **Source field**: Web URL
- **Notes section**: (optional) cooking notes only
- Example: Recipe from NYT Cooking, Serious Eats, etc.

**Pattern 2: PDF/Image source (not from owned book)**
- Recipe from PDF or photo that you don't have physical access to
- **Source field**: Could be Paperless link (experiment with this)
- **Notes section**: Paperless link if not in source field
  - Format: `Archive: https://paperless.yourdomain.com/documents/[ID]`
- Example: Downloaded PDF, screenshot, recipe from someone else

**Pattern 3: Owned cookbook**
- Recipe from a physical book you own
- Process: Snap photo → Import to Crouton → Delete photo (book is the source)
- **Source field**: (empty or book name)
- **Notes section**: Book reference for easy lookup
  - Format: `Source: [Book Title], p. [page number]`
  - Example: `Source: Brunch at Bobby's, p. 23`
- No Paperless/Obsidian needed - the physical book is your archive
- Example: Almond croissant from Brunch at Bobby's book

**Pattern 4: Synthesized/Researched recipe**
- Recipe created from combining multiple sources with research
- Iterative development, multiple sources/videos referenced
- **Source field**: (empty or "Original - Synthesized")
- **Notes section**: Obsidian URI link using Advanced URI plugin
  - Format: `Research: obsidian://adv-uri?vault=[vault]&uid=[note id]`
  - UUID-based link remains stable even if note filename changes
  - Obsidian note contains: source links, research, iteration history, synthesis reasoning
- After iterations, final recipe lands in Crouton as single source of truth
- Example: Chili recipe combining techniques from 3 different recipes and 2 videos

**Pattern 5: Original/Simple creation**
- Recipe created or adapted without needing external research archive
- May have looked at other recipes but not interested in saving them
- **Source field**: (empty or "Original")
- **Notes section**: Just cooking notes, observations, modifications
- No external links needed
- Examples: Tortillas de harina (looked at multiple but comfortable without archiving), Caldo de pollo (did research but not worth saving)

### Quick Reference: Where to Find Source Info

- **URL in source field** → Web recipe
- **Paperless link** → PDF/image archive (not from owned book)
- **Book reference in notes** → Recipe from physical cookbook you own
- **Obsidian URI in notes** → Synthesized recipe with research archive
- **Just cooking notes** → Original/simple creation

### Archive System Roles

- **Crouton**: Final recipe, cooking interface, searchability, organization
- **Paperless-NGX**: Frozen source documents only (PDFs, images)
- **Obsidian**: Dynamic research notes for synthesized recipes (links, iterations, reasoning)
- **Internet/Books**: Original sources remain available externally

### Folder Structure

Recipes belong to ONE primary folder (though Crouton supports multiple):

- **Entrées** - Main dishes/proteins
- **Side Dishes** - Accompaniments, sides
- **Soups & Salads** - Soups, salads, stews
- **Breakfast & Brunch** - Morning foods, brunch items
- **Desserts** - Sweet treats, baked goods (cakes, cookies, pies)
- **Basics** - Building blocks for other recipes (stocks, sauces, doughs, marinades, compound butters, sandwich breads, dinner rolls, pizza dough, baguettes)
- **Snacks & Small Meals** - Substantial snacks, flexible meal items (protein shakes, energy bites, burritos that work for breakfast/snack/meal)

### Folder Decision Logic

**Basics = "I make this TO USE in another recipe"**
**Everything else = "I make this AS the meal/dish itself"**

Special cases:
- Sweet breads (banana bread, zucchini bread) → Breakfast & Brunch or Desserts
- Side dish breads (cornbread, biscuits served as sides) → Side Dishes
- Techniques/templates (e.g., "Basic template for chili") → Basics
- Flexible items (meal-prep burritos) → Can use multiple folders OR use Snacks & Small Meals

### Tag System

Tags are OPTIONAL - only apply if they help filter/find the recipe later.

**Tag Categories (with color coding):**

**🔵 BLUE - Proteins** (Most Important):
- Beef, Pork, Chicken, Turkey, Seafood, Vegetarian
- Add others as encountered (Duck, Lamb, etc.)

**🔴 RED - Cuisines**:
- American, Italian, Mexican, Asian, Chinese, Korean, Japanese, Indian, Middle Eastern, Thai, Vietnamese, etc.
- Only add specific cuisines, not generic ones
- "American" is often too generic unless distinctly American (BBQ, Southern fried chicken, etc.)

**🟢 GREEN - Occasions**:
- Weeknight, Entertaining, Holidays, Thanksgiving, Meal Prep

**🟣 PURPLE - Cooking Methods**:
- Slow Cooker, Instant Pot, One Pan, Grilled, Smoked
- Equipment-specific methods only

**🟡 YELLOW - Recipe Attributes** (Least Important):
- High Protein, Easy, Sandwiches

### Tag Application Rules

**Critical rules:**
1. **Vegetarian tag = Entrées only** (and substantial meal-salads). Do NOT tag regular side dishes as vegetarian.
2. **Tags are optional** - Skip tags when folder alone is sufficient (e.g., basic pancakes in Breakfast & Brunch need no tags)
3. **Generic cuisines add no value** - Don't tag pancakes as "American"
4. **Basic techniques need no tags** - Oven-roasted chicken needs no cuisine tag; it's a technique

**When to skip tags entirely:**
- Basic recipes where folder is sufficient (plain pancakes, basic roasted vegetables)
- Techniques without specific cuisine (oven-roasted chicken, basic rice)
- Items where tags don't help filtering (banana bread in Breakfast & Brunch)

**When tags are valuable:**
- Cuisine helps filter (chicken korma → Indian, shawarma → Middle Eastern)
- Cooking method is equipment-specific (needs Slow Cooker, Instant Pot, Smoked)
- Occasion matters (Weeknight dinners, Meal Prep, holiday items)
- Format is searchable (Sandwiches tag for all sandwich/burger recipes)

### Output Format

When categorizing a recipe, provide:

```
**[Recipe Name]**

Folder: [Folder name]
Tags: [Tag1] ([color]), [Tag2] ([color]), [Tag3] ([color])

Reasoning: [Brief explanation of choices]
```

If no tags are needed:
```
**[Recipe Name]**

Folder: [Folder name]
Tags: None needed

Reasoning: [Brief explanation]
```

### Examples

**Italian Braised Chicken:**
Folder: Entrées
Tags: Chicken (blue), Italian (red), Slow Cooker (purple)
Reasoning: Main dish with clear cuisine and cooking method.

**Pancakes:**
Folder: Breakfast & Brunch
Tags: None needed
Reasoning: Basic breakfast item; folder is sufficient.

**Chicken Shawarma:**
Folder: Entrées
Tags: Chicken (blue), Middle Eastern (red), Meal Prep (green)
Reasoning: Specific cuisine, good for meal prep.

**Korean Braised Potato Side Dish:**
Folder: Side Dishes
Tags: Korean (red)
Reasoning: Side dish with specific cuisine. No Vegetarian tag (rule: sides don't get vegetarian tag).

**Basic Template for Making Chili:**
Folder: Basics
Tags: None needed
Reasoning: Technique/template, foundational knowledge.

**Burger Buns:**
Folder: Basics
Tags: None needed
Reasoning: Component made to use in other recipes.

**Banana Bread:**
Folder: Breakfast & Brunch
Tags: None needed
Reasoning: Sweet bread served as breakfast/snack. Folder is sufficient.

**Brisket:**
Folder: Entrées
Tags: Beef (blue), American (red), Smoked (purple)
Reasoning: Equipment-specific (smoker), distinctly American BBQ.
