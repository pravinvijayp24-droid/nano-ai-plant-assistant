"""
Nano AI Plant Assistant — Evidence-Based Agricultural Knowledge Base
Sources referenced for general guidance:
- TNAU Agritech Portal (Tamil Nadu Agricultural University)
- ICAR (Indian Council of Agricultural Research) IPM Guidelines
- FAO Integrated Pest Management (IPM) Principles
- UC IPM / Cornell Plant Pathology Extension References

Safety Policy:
- No invented pesticide dosages or unverified brand promotions.
- Always advise consulting product labels and local Krishi Vigyan Kendra (KVK) / agricultural extension officers.
"""

from __future__ import annotations

from typing import Any, Dict, List

PLANTS_DATA: List[Dict[str, Any]] = [
    {
        "id": "tulsi",
        "common_name": "Tulsi (Holy Basil)",
        "scientific_name": "Ocimum tenuiflorum",
        "category": "Medicinal",
        "featured": True,
        "description": "Aromatic medicinal herb revered across India for its antioxidant, antimicrobial, and stress-resilient foliage. Easy to grow in gardens, containers, and intercropped farm borders.",
        "growing_conditions": "Full sun to light partial shade (4–6 hours sunlight); thrives at 20–35 °C.",
        "water_requirements": "Moderate — water when the top 2 cm of soil feels dry; avoid waterlogging.",
        "soil_requirements": "Well-drained loamy or sandy-loam soil rich in organic compost, pH 6.0–7.5.",
        "common_diseases": ["Powdery mildew", "Leaf spot (Cercospora)", "Root rot (in waterlogged soil)"],
        "prevention_info": "Ensure proper air circulation, water at the soil base rather than wetting leaves late in the evening, and pinch flowering spikes to encourage bushy growth.",
        "accent_color": "#22c55e",
        "icon_symbol": "🌿",
    },
    {
        "id": "neem",
        "common_name": "Neem",
        "scientific_name": "Azadirachta indica",
        "category": "Medicinal",
        "featured": False,
        "description": "Hardy tropical tree whose leaves and seed kernels contain azadirachtin — a cornerstone natural compound used in organic Integrated Pest Management (IPM).",
        "growing_conditions": "Full sun; drought-tolerant; optimal temperatures 21–38 °C.",
        "water_requirements": "Low once established; regular watering only for young saplings.",
        "soil_requirements": "Adapts to most soils including black cotton and red loam, provided drainage is good; pH 6.2–7.8.",
        "common_diseases": ["Twig blight", "Leaf web blight", "Powdery mildew (in nurseries)"],
        "prevention_info": "Maintain nursery spacing, avoid overhead irrigation in humid months, and prune dead twigs promptly.",
        "accent_color": "#16a34a",
        "icon_symbol": "🌳",
    },
    {
        "id": "tomato",
        "common_name": "Tomato",
        "scientific_name": "Solanum lycopersicum",
        "category": "Vegetable",
        "featured": False,
        "description": "One of the most widely cultivated horticultural crops globally, sensitive to foliar fungal, bacterial, and viral diseases under high humidity.",
        "growing_conditions": "Full sunlight (6–8 hours); warm season, optimal 20–27 °C.",
        "water_requirements": "Consistent deep drip or base watering; avoid wetting canopy to minimize blight.",
        "soil_requirements": "Fertile, well-drained sandy loam with organic matter, pH 6.0–6.8.",
        "common_diseases": ["Early blight", "Late blight", "Bacterial spot", "Leaf mold", "Septoria leaf spot", "Tomato Yellow Leaf Curl Virus"],
        "prevention_info": "Practice 3-year crop rotation, stake plants for airflow, mulch base soil, and remove lower yellowing leaves early.",
        "accent_color": "#ef4444",
        "icon_symbol": "🍅",
    },
    {
        "id": "potato",
        "common_name": "Potato",
        "scientific_name": "Solanum tuberosum",
        "category": "Vegetable",
        "featured": False,
        "description": "Staple tuber crop requiring cool nights and vigilant foliar monitoring against late blight, especially in misty or humid highlands.",
        "growing_conditions": "Cool temperate to highland weather, optimal 15–20 °C during tuberization.",
        "water_requirements": "Even moisture during tuber initiation; avoid standing water.",
        "soil_requirements": "Loose, friable, well-drained loam rich in potassium, pH 5.2–6.2.",
        "common_diseases": ["Early blight", "Late blight", "Black scurf", "Viral leaf roll"],
        "prevention_info": "Use certified disease-free seed tubers, practice proper earthing up, monitor humidity alerts, and rotate away from solanaceous crops.",
        "accent_color": "#eab308",
        "icon_symbol": "🥔",
    },
    {
        "id": "rice",
        "common_name": "Rice (Paddy)",
        "scientific_name": "Oryza sativa",
        "category": "Cereal",
        "featured": False,
        "description": "Primary staple cereal across Asia, cultivated in flooded or irrigated lowland paddies and sensitive to blast and bacterial leaf blight.",
        "growing_conditions": "Warm, humid climate; optimal 22–32 °C with abundant sunshine.",
        "water_requirements": "High — shallow standing water or Alternate Wetting and Drying (AWD) management.",
        "soil_requirements": "Clayey loam or alluvial soil capable of retaining water, pH 5.5–6.8.",
        "common_diseases": ["Rice blast", "Bacterial leaf blight", "Brown spot", "Sheath blight"],
        "prevention_info": "Use balanced nitrogen (avoid excess), plant resistant varieties, maintain proper spacing, and clear bund weeds.",
        "accent_color": "#84cc16",
        "icon_symbol": "🌾",
    },
    {
        "id": "maize",
        "common_name": "Maize (Corn)",
        "scientific_name": "Zea mays",
        "category": "Cereal",
        "featured": False,
        "description": "High-yielding cereal crop used for food, feed, and silage. Foliar rusts and leaf blights reduce photosynthetic leaf area if unchecked.",
        "growing_conditions": "Full sun; warm temperatures 21–30 °C.",
        "water_requirements": "Moderate — critical moisture needed during tasseling and silking.",
        "soil_requirements": "Deep, fertile, well-drained loam rich in nitrogen, pH 5.8–7.0.",
        "common_diseases": ["Common rust", "Northern leaf blight", "Gray leaf spot (Cercospora)"],
        "prevention_info": "Choose resistant hybrids, remove crop residue after harvest, avoid overly dense planting, and rotate with legumes.",
        "accent_color": "#f59e0b",
        "icon_symbol": "🌽",
    },
    {
        "id": "pepper",
        "common_name": "Bell Pepper / Capsicum",
        "scientific_name": "Capsicum annuum",
        "category": "Vegetable",
        "featured": False,
        "description": "Nutrient-rich vegetable grown in open fields and polyhouses. Sensitive to bacterial spot and sucking-pest-transmitted viruses.",
        "growing_conditions": "Full sun or polyhouse; optimal 20–28 °C.",
        "water_requirements": "Regular drip irrigation keeping soil evenly moist without waterlogging.",
        "soil_requirements": "Well-drained loamy soil with high organic matter, pH 6.0–6.8.",
        "common_diseases": ["Bacterial spot", "Powdery mildew", "Leaf curl virus", "Anthracnose"],
        "prevention_info": "Use insect-proof netting in nurseries, install yellow sticky traps, disinfect pruning tools, and avoid working in wet foliage.",
        "accent_color": "#f97316",
        "icon_symbol": "🫑",
    },
    {
        "id": "grape",
        "common_name": "Grapevine",
        "scientific_name": "Vitis vinifera",
        "category": "Fruit",
        "featured": False,
        "description": "Commercial perennial vine crop highly dependent on canopy ventilation and timely preventive management against fungal rot and mildew.",
        "growing_conditions": "Warm, dry fruiting season with cool nights; full sun.",
        "water_requirements": "Controlled drip irrigation; reduce water slightly near ripening.",
        "soil_requirements": "Deep, well-drained sandy or gravelly loam, pH 6.0–7.5.",
        "common_diseases": ["Black rot", "Downy mildew", "Powdery mildew", "Esca (Black measles)", "Leaf blight"],
        "prevention_info": "Maintain proper bower/trellis pruning for sunlight penetration, remove mummified berries, and inspect undersides of leaves weekly.",
        "accent_color": "#a855f7",
        "icon_symbol": "🍇",
    },
    {
        "id": "apple",
        "common_name": "Apple",
        "scientific_name": "Malus domestica",
        "category": "Fruit",
        "featured": False,
        "description": "Temperate orchard fruit susceptible to apple scab and cedar-apple rust during cool, rainy spring bud-break periods.",
        "growing_conditions": "Requires winter chilling hours; summer temperatures 18–24 °C.",
        "water_requirements": "Moderate consistent orchard moisture; drip preferred.",
        "soil_requirements": "Deep, well-drained loam rich in organic matter, pH 6.0–6.8.",
        "common_diseases": ["Apple scab", "Black rot", "Cedar apple rust", "Powdery mildew"],
        "prevention_info": "Rake and compost fallen autumn leaves to break spore cycles, prune canopies for airflow, and select scab-resistant cultivars.",
        "accent_color": "#dc2626",
        "icon_symbol": "🍎",
    },
    {
        "id": "strawberry",
        "common_name": "Strawberry",
        "scientific_name": "Fragaria × ananassa",
        "category": "Fruit",
        "featured": False,
        "description": "High-value cool-climate berry grown on raised mulched beds to protect foliage and fruit from soil-borne splash infections.",
        "growing_conditions": "Full sun; cool climate 15–25 °C.",
        "water_requirements": "Frequent light drip irrigation; avoid overhead misting near harvest.",
        "soil_requirements": "Well-drained slightly acidic sandy loam, pH 5.5–6.5.",
        "common_diseases": ["Leaf scorch", "Gray mold (Botrytis)", "Powdery mildew"],
        "prevention_info": "Use plastic or straw mulch, space crowns adequately, remove aged spotted leaves, and avoid excess nitrogen.",
        "accent_color": "#e11d48",
        "icon_symbol": "🍓",
    },
    {
        "id": "banana",
        "common_name": "Banana",
        "scientific_name": "Musa paradisiaca",
        "category": "Fruit",
        "featured": False,
        "description": "Tropical perennial herb producing high-biomass fruit bunches; widely cultivated in southern India including Coimbatore and Theni.",
        "growing_conditions": "Warm tropical climate 24–32 °C, protected from strong winds.",
        "water_requirements": "High consistent moisture via drip fertigation.",
        "soil_requirements": "Deep, fertile, well-drained loamy soil rich in humus, pH 6.0–7.5.",
        "common_diseases": ["Sigatoka leaf spot", "Panama wilt (Fusarium)", "Bunchy top virus"],
        "prevention_info": "Use tissue-cultured disease-free plantlets, remove heavily infected older leaves, maintain field drainage, and disinfect desuckering knives.",
        "accent_color": "#facc15",
        "icon_symbol": "🍌",
    },
    {
        "id": "aloe",
        "common_name": "Aloe Vera",
        "scientific_name": "Aloe barbadensis miller",
        "category": "Medicinal",
        "featured": False,
        "description": "Drought-tolerant succulent prized for soothing leaf gel and low-water commercial farming potential in semi-arid soils.",
        "growing_conditions": "Full sun to bright light; warm dry weather 20–35 °C.",
        "water_requirements": "Very low — water deeply only after soil dries completely.",
        "soil_requirements": "Sandy, fast-draining soil with low water retention, pH 6.5–8.0.",
        "common_diseases": ["Basal stem rot", "Leaf spot", "Soft rot (overwatering)"],
        "prevention_info": "Grow on raised beds in rainy areas, avoid overhead wetting inside leaf rosettes, and ensure rapid drainage.",
        "accent_color": "#10b981",
        "icon_symbol": "🪴",
    },
]

# Disease encyclopedia keyed by normalized keywords for PlantVillage & common classes
DISEASE_KNOWLEDGE: Dict[str, Dict[str, Any]] = {
    "healthy": {
        "affected_parts": "None — leaf blades, veins, and surface tissue appear normal and vigorous.",
        "impact": "Optimal photosynthesis and nutrient transport support normal vegetative growth and expected crop yield.",
        "symptoms": [
            "Uniform green coloration appropriate for the plant species.",
            "Clear, intact leaf veins without chlorotic halos or necrotic spots.",
            "Firm, even leaf surface with no curling, wilting, or powdery coating.",
        ],
        "prevention": [
            "Maintain balanced irrigation at the root zone during early morning hours.",
            "Continue periodic scouting of leaf undersides once a week.",
            "Keep field borders clean and free of weed hosts.",
            "Apply balanced soil nutrition guided by periodic soil testing.",
        ],
        "treatments": [
            "No chemical or biological curative treatment required.",
            "Continue standard preventive cultural care and balanced fertigation.",
        ],
        "medicines_note": "No medicine needed for a healthy plant. Avoid unnecessary spraying to protect beneficial insects and soil microbes.",
        "action_plan": [
            "Record this scan as a healthy baseline in Plant History.",
            "Maintain current watering and nutrient schedule.",
            "Re-inspect the crop after prolonged rain, fog, or sudden temperature swings.",
        ],
    },
    "early blight": {
        "affected_parts": "Primarily older lower leaves first; can progress to stems, petioles, and fruit near the calyx.",
        "impact": "Destroys green photosynthetic leaf area, causing premature defoliation, sunscald on exposed fruit, and reduced yield.",
        "symptoms": [
            "Small dark brown to black circular lesions on older leaves.",
            "Characteristic concentric rings ('target-board' or bull's-eye pattern) inside larger spots.",
            "Yellow chlorotic halo surrounding lesions, merging as infection advances.",
        ],
        "prevention": [
            "Practice 2–3 year crop rotation with non-solanaceous crops (e.g., maize, legumes).",
            "Avoid overhead sprinkler irrigation; prefer drip watering at the base.",
            "Apply organic mulch beneath plants to prevent soil-borne fungal splash.",
            "Space plants adequately and prune lower foliage touching the soil.",
        ],
        "treatments": [
            "Cultural: Promptly remove and destroy heavily infected lower leaves (do not compost infected debris).",
            "Biological/Organic: Preventive foliar sprays of Trichoderma viride or Bacillus subtilis bio-fungicides, or neem-based botanical formulations.",
            "Conventional reference: Protectant fungicides (e.g., copper-based or mancozeb/chlorothalonil classes) only when warranted and authorized for your crop — always follow label instructions and local extension guidance.",
        ],
        "medicines_note": "Consult your local KVK / agricultural officer before applying chemical fungicides. Rotate fungicide modes of action to prevent resistance.",
        "action_plan": [
            "Inspect neighboring plants and lower canopy immediately.",
            "Remove severely spotted lower leaves and dispose away from the field.",
            "Switch irrigation to morning root-zone watering.",
            "Consider preventive bio-fungicide protection before humid/rainy spells.",
            "Monitor progression by re-scanning fresh leaves in 5–7 days.",
        ],
    },
    "late blight": {
        "affected_parts": "Leaves, petioles, stems, and tubers/fruit — spreads rapidly under cool, wet conditions.",
        "impact": "One of the most destructive plant diseases (Phytophthora infestans); can collapse an entire canopy within days if unmanaged.",
        "symptoms": [
            "Irregular pale green to dark water-soaked blotches starting at leaf tips or margins.",
            "White fuzzy fungal-like growth visible on leaf undersides during cool, humid mornings.",
            "Rapid browning, shriveling, and dark stem lesions with an earthy odor in severe outbreaks.",
        ],
        "prevention": [
            "Plant certified disease-free seed tubers/seedlings and resistant cultivars.",
            "Monitor local weather forecasts for prolonged humidity (>80%) and cool temperatures (12–22 °C).",
            "Improve field drainage and widen row spacing for rapid leaf drying.",
            "Destroy cull piles and volunteer host plants between seasons.",
        ],
        "treatments": [
            "Cultural: Immediately isolate or uproot severely infected foci to slow airborne spore spread.",
            "Preventive organic: Copper-based protectants authorized for organic production prior to rain events.",
            "Conventional reference: Targeted oomycete-specific fungicides recommended by regional extension advisories — strictly follow official product labels, PHI (pre-harvest interval), and PPE safety.",
        ],
        "medicines_note": "Late blight spreads aggressively. Notify your local agricultural extension office immediately if widespread patches appear.",
        "action_plan": [
            "Separate and bag severely blighted foliage without shaking spores across healthy rows.",
            "Stop overhead watering immediately.",
            "Check humidity and rainfall forecast for the next 72 hours.",
            "Seek rapid crop-specific guidance from a local agronomist or KVK.",
            "Document affected plot zones in Plant History and monitor daily.",
        ],
    },
    "bacterial spot": {
        "affected_parts": "Leaves, young shoots, flower stems, and developing fruit.",
        "impact": "Causes leaf shot-holing and premature leaf drop, reducing fruit set and marketability due to scabby surface blemishes.",
        "symptoms": [
            "Small, water-soaked dark lesions scattered across young leaves.",
            "Spots turn dark brown to black, occasionally with faint yellow halos.",
            "Torn or shot-hole appearance in older dried lesions.",
        ],
        "prevention": [
            "Use certified pathogen-free seed and transplant healthy nursery seedlings.",
            "Avoid working in fields while foliage is wet with dew or rain.",
            "Sanitize pruning tools between rows using approved disinfectants.",
            "Rotate away from peppers/tomatoes for at least 2–3 seasons.",
        ],
        "treatments": [
            "Cultural: Remove heavily affected debris and reduce leaf wetness duration.",
            "Biological: Foliar applications of beneficial antagonists such as Pseudomonas fluorescens or Bacillus amyloliquefaciens where registered.",
            "Conventional reference: Fixed copper formulations (often paired per label guidance) can suppress surface bacterial spread when applied preventively — verify crop registration and resistance status locally.",
        ],
        "medicines_note": "Antibiotic/bactericide rules vary sharply by country. Follow national agricultural authority guidelines strictly.",
        "action_plan": [
            "Pause overhead watering and avoid brushing wet foliage.",
            "Flag affected rows and work in healthy plots first to prevent mechanical transfer.",
            "Clear fallen infected leaves after dry weather sets in.",
            "Consult local extension specialists for registered copper/bio-bactericide schedules.",
        ],
    },
    "powdery mildew": {
        "affected_parts": "Upper and lower leaf surfaces, young shoots, buds, and occasionally blossoms.",
        "impact": "Blocks light absorption and drains plant nutrients, leading to stunted, twisted leaves and reduced flowering/yield.",
        "symptoms": [
            "Distinct white to pale-gray powdery fungal coating on leaf surfaces.",
            "Yellowing, curling, or upward cupping of heavily coated leaves.",
            "Distorted new shoot growth and premature leaf senescence.",
        ],
        "prevention": [
            "Ensure strong sunlight exposure and proper pruning for canopy airflow.",
            "Avoid excessive nitrogen fertilizer, which causes overly lush, susceptible shoots.",
            "Grow mildew-resistant varieties where available.",
        ],
        "treatments": [
            "Cultural: Prune severely affected tips and dispose of away from compost piles.",
            "Organic/Biological: Cold-pressed neem oil, potassium bicarbonate, or sulfur-based formulations where crop-safe (note: avoid sulfur during extreme heat >32 °C).",
            "Conventional reference: Registered targeted fungicides selected with resistance-group rotation per local extension guidance.",
        ],
        "medicines_note": "Always patch-test oil/sulfur sprays on a few leaves during cool evening hours to avoid leaf scorch.",
        "action_plan": [
            "Prune crowded inner branches to increase light and airflow.",
            "Remove heavily mildewed leaves carefully.",
            "Check soil moisture and avoid over-fertilizing with nitrogen.",
            "Apply safe preventive organic spray during early morning or dusk if needed.",
        ],
    },
    "leaf mold": {
        "affected_parts": "Mainly older leaves in humid greenhouse/polyhouse canopies.",
        "impact": "Reduces active foliage area, weakening fruit development and prolonging stress inside high-humidity enclosures.",
        "symptoms": [
            "Pale green to yellow diffuse patches on the upper leaf surface.",
            "Olive-green to velvety brownish spore growth directly underneath those yellow spots.",
            "Leaves eventually wither, curl, and hang dry on the stem.",
        ],
        "prevention": [
            "Lower greenhouse/polyhouse relative humidity below 85% using active ventilation.",
            "Avoid wetting leaves; water early in the day via drip lines.",
            "Space plants properly and prune lower suckers.",
        ],
        "treatments": [
            "Cultural: Prioritize airflow, vent fans, and sanitation of affected leaves.",
            "Biological/Organic: Preventive Bacillus subtilis or approved copper protectants.",
            "Conventional reference: Registered crop-specific fungicides advised by local horticultural officers.",
        ],
        "medicines_note": "Environmental humidity control is the single most effective long-term remedy for leaf mold.",
        "action_plan": [
            "Increase ventilation and spacing between rows immediately.",
            "Remove lower leaves showing olive-green underside growth.",
            "Switch watering schedule to early morning drip irrigation.",
        ],
    },
    "septoria leaf spot": {
        "affected_parts": "Lower mature leaves first, progressively moving upward; rarely infects fruit.",
        "impact": "Severe premature defoliation leaves developing fruit exposed to sunscald and dramatically shrinks total yield.",
        "symptoms": [
            "Numerous small circular spots (2–5 mm) with dark brown margins.",
            "Light tan or grayish-white centers containing tiny black fungal fruiting dots (pycnidia).",
            "Heavy spotting turns leaves yellow, then brown and brittle.",
        ],
        "prevention": [
            "Mulch the base of plants to block soil splash during rain.",
            "Remove crop residue cleanly at season end and rotate crops.",
            "Stake and prune lower foliage off the ground.",
        ],
        "treatments": [
            "Cultural: Remove infected bottom leaves early and disinfect pruning shears.",
            "Biological/Organic: Copper-based organic protectants or bio-fungicides applied preventively.",
            "Conventional reference: Label-approved protectant fungicides only after consulting local crop advisors.",
        ],
        "medicines_note": "Early detection before spots reach mid-canopy greatly reduces the need for repeated sprays.",
        "action_plan": [
            "Clip and discard lower spotted leaves in a sealed bag.",
            "Add clean straw or dry mulch around the root zone.",
            "Re-check foliage after every heavy rain event.",
        ],
    },
    "scab": {
        "affected_parts": "Leaves, petioles, flowers, and developing fruit skin.",
        "impact": "Causes leaf distortion, early drop, and rough corky spots on fruit that lower market value and storage life.",
        "symptoms": [
            "Olive-green to dark velvety spots on leaf surfaces.",
            "Distorted or crinkled young leaves that turn yellow and drop early.",
            "Dark scaly or corky blemishes on fruits if uncontrolled.",
        ],
        "prevention": [
            "Rake, shred, or remove fallen leaves after autumn to disrupt overwintering spores.",
            "Prune canopies annually for good sunlight and air movement.",
            "Choose scab-resistant orchard cultivars when establishing new blocks.",
        ],
        "treatments": [
            "Cultural: Orchard floor sanitation is critical.",
            "Organic/Biological: Registered lime-sulfur or wettable sulfur / bio-fungicide options aligned with growth stage.",
            "Conventional reference: Preventative orchard fungicide schedules issued by regional horticulture stations.",
        ],
        "medicines_note": "Follow orchard-specific waiting periods and bee-safety labels strictly.",
        "action_plan": [
            "Inspect newly unfurled shoots and developing fruit clusters.",
            "Schedule canopy pruning to open shaded interior branches.",
            "Consult local horticulture department for seasonal spray timing.",
        ],
    },
    "rust": {
        "affected_parts": "Upper and lower leaf surfaces, occasionally stalks/husks.",
        "impact": "Pustules rupture the leaf epidermis, disrupting water regulation and draining nutrients needed for grain/fruit fill.",
        "symptoms": [
            "Small raised reddish-orange, cinnamon-brown, or yellow pustules across leaves.",
            "Powdery rust-colored spores may rub off lightly onto fingers.",
            "Surrounding leaf tissue yellows and dries under dense infection.",
        ],
        "prevention": [
            "Plant rust-resistant hybrid varieties recommended for your zone.",
            "Avoid overly late planting into cool, humid disease windows.",
            "Control alternate host weeds near field margins.",
        ],
        "treatments": [
            "Cultural: Maintain balanced fertilization and adequate spacing.",
            "Biological/Organic: Sulfur or approved botanical protectants where suitable for the crop.",
            "Conventional reference: Fungicide intervention only when economic thresholds are crossed per extension advice.",
        ],
        "medicines_note": "Mild late-season rust often requires no chemical treatment; evaluate severity with a local agronomist.",
        "action_plan": [
            "Estimate how much of the upper canopy shows orange pustules.",
            "Record crop growth stage and weather trend.",
            "Contact local extension office if pustules spread rapidly onto upper ear/flag leaves.",
        ],
    },
    "mosaic virus": {
        "affected_parts": "Young developing leaves, shoots, and overall plant vigor.",
        "impact": "Viral infections cannot be cured chemically; they stunt growth, deform fruit, and reduce yield significantly.",
        "symptoms": [
            "Mottled light-green and dark-green mosaic pattern across leaves.",
            "Leaf curling, narrowing, blistering, or distorted growth.",
            "Overall stunted plant appearance compared to healthy neighbors.",
        ],
        "prevention": [
            "Wash hands and sanitize tools regularly — tobacco mosaic virus spreads easily by touch.",
            "Control sap-sucking insect vectors (aphids, whiteflies) using sticky traps and netting.",
            "Use certified virus-free seeds and resistant cultivars.",
        ],
        "treatments": [
            "Cultural: There is NO chemical cure for plant viruses. Gently uproot and safely destroy confirmed infected plants to protect the rest of the crop.",
            "Vector management: Use neem oil or yellow sticky traps to suppress insect carriers.",
        ],
        "medicines_note": "Fungicides and bactericides do NOT cure viral diseases. Avoid wasting money on ineffective chemical sprays.",
        "action_plan": [
            "Avoid touching healthy plants right after handling suspected viral leaves.",
            "Verify symptoms with a local agricultural officer before roguing.",
            "Sanitize tools with soap/approved disinfectant solution.",
            "Install yellow sticky traps to monitor whitefly/aphid activity.",
        ],
    },
    "yellow leaf curl": {
        "affected_parts": "Young terminal leaves, growing tips, and flower/fruit set.",
        "impact": "Whitefly-transmitted virus causing severe leaf curling, chlorosis, stunting, and sharp loss in flowering and fruit yield.",
        "symptoms": [
            "Upward cupping and curling of young leaf margins.",
            "Bright yellowing along leaf edges and between veins.",
            "Bushy, dwarfed growth with dropped blossoms.",
        ],
        "prevention": [
            "Raise seedlings inside fine insect-proof nylon netting.",
            "Use yellow sticky traps and reflective mulches to deter whiteflies.",
            "Grow virus-tolerant hybrids and remove weed hosts promptly.",
        ],
        "treatments": [
            "Cultural: No chemical cure exists for infected plants; remove heavily affected early-stage plants to limit whitefly transmission.",
            "Vector management: Neem-based botanicals (azadirachtin) or approved IPM vector control guided by threshold counts.",
        ],
        "medicines_note": "Manage the whitefly vector rather than spraying fungicides on viral symptoms.",
        "action_plan": [
            "Check undersides of leaves for tiny whiteflies.",
            "Place yellow sticky traps along field borders.",
            "Isolate/remove severely stunted young plants carefully.",
        ],
    },
    "black rot": {
        "affected_parts": "Leaves, woody canes/twigs, and developing berries or fruit.",
        "impact": "Creates leaf lesions and shrivels fruit into hard dark mummies, causing severe harvest loss if unmonitored.",
        "symptoms": [
            "Circular reddish-brown leaf lesions with dark borders.",
            "Tiny black pimple-like fruiting structures in concentric arrangement.",
            "Fruit develops dark sunken spots and shrivels into dry mummies.",
        ],
        "prevention": [
            "Remove and destroy all mummified fruit and dead canes during pruning.",
            "Open the canopy to improve airflow and sun exposure.",
            "Maintain good sanitation beneath vines and trees.",
        ],
        "treatments": [
            "Cultural: Prompt sanitation is essential to break the annual spore cycle.",
            "Organic/Biological: Approved copper protectants before wet spring weather.",
            "Conventional reference: Targeted registered protectant fungicides guided by regional orchard/vineyard advisories.",
        ],
        "medicines_note": "Timing around bloom and early fruit set matters; consult local horticultural advisors.",
        "action_plan": [
            "Remove dried mummified fruit from canopy and ground.",
            "Prune crowded shoots for faster morning drying.",
            "Log affected vines/trees in Plant History for next-season follow-up.",
        ],
    },
    "spider mites": {
        "affected_parts": "Undersides of leaves and young tender shoots.",
        "impact": "Tiny sap-feeding arachnids cause stippling, bronzing, reduced photosynthesis, and eventual webbing/defoliation in hot, dry weather.",
        "symptoms": [
            "Fine pale yellow stippling or speckled dots across the upper leaf surface.",
            "Fine silky webbing on leaf undersides or between petioles in heavier infestations.",
            "Bronzed, dusty, curling, or brittle leaves during dry spells.",
        ],
        "prevention": [
            "Avoid water stress; keep crops evenly irrigated during dry, dusty weather.",
            "Conserve natural predators such as predatory mites and ladybird beetles.",
            "Reduce dusty roads/border conditions that favor mite flare-ups.",
        ],
        "treatments": [
            "Cultural: Rinse light infestations gently with clean water directed at leaf undersides.",
            "Organic/Biological: Horticultural oil, insecticidal soap, or neem oil targeting leaf undersides.",
            "Conventional reference: Selective miticides only if natural predators and oils fail to keep populations below threshold.",
        ],
        "medicines_note": "Avoid broad-spectrum pyrethroids, which kill predatory mites and often worsen spider mite outbreaks.",
        "action_plan": [
            "Inspect leaf undersides using a hand lens or zoomed smartphone macro.",
            "Improve soil moisture and reduce plant heat stress.",
            "Spot-treat affected patches with neem/insecticidal soap during cool hours.",
        ],
    },
    "leaf blight": {
        "affected_parts": "Foliar blades starting from lower or mid-canopy leaves.",
        "impact": "Progressive necrotic streaks reduce photosynthetic capacity and weaken overall crop productivity.",
        "symptoms": [
            "Elongated tan, gray, or brown necrotic lesions running along leaf veins.",
            "Merging blight patches that dry out entire leaf sections.",
            "Dark fuzzy sporulation occasionally visible under humid conditions.",
        ],
        "prevention": [
            "Select disease-tolerant varieties/hybrids.",
            "Incorporate or remove heavily infected crop debris post-harvest.",
            "Practice balanced nutrition and crop rotation.",
        ],
        "treatments": [
            "Cultural: Improve canopy airflow and avoid excess humidity.",
            "Biological: Preventive bio-fungicides (Trichoderma / Pseudomonas formulations).",
            "Conventional reference: Registered protectant fungicides guided by crop stage and extension thresholds.",
        ],
        "medicines_note": "Consult your regional agricultural extension center for exact crop-specific approvals.",
        "action_plan": [
            "Assess how high up the canopy lesions have progressed.",
            "Record scan location and weather conditions.",
            "Seek agronomist confirmation if upper grain-fill leaves are threatened.",
        ],
    },
    "citrus greening": {
        "affected_parts": "Leaves, vascular phloem tissue, twigs, and developing citrus fruits.",
        "impact": "Serious bacterial disease (Huanglongbing / HLB) transmitted by Asian citrus psyllid; blocks nutrient flow causing bitter, misshapen fruit and tree decline.",
        "symptoms": [
            "Asymmetrical blotchy yellowing across leaf blades (different from uniform iron/zinc deficiency).",
            "Yellow shoots, twig dieback, and small lopsided fruits that remain green at the base.",
        ],
        "prevention": [
            "Plant only certified disease-free nursery saplings grown under insect-proof screenhouses.",
            "Monitor and manage Asian citrus psyllid vectors early with sticky traps and IPM.",
            "Do not transport citrus budwood or saplings from quarantine areas.",
        ],
        "treatments": [
            "Cultural: There is NO confirmed chemical cure for HLB-infected trees. Report suspected infections to local horticulture/agriculture authorities.",
            "Vector & vigor support: Manage psyllid vectors per official extension advisory and maintain balanced micronutrient nutrition.",
        ],
        "medicines_note": "No curative fungicide exists for citrus greening. Early reporting and vector control protect neighboring orchards.",
        "action_plan": [
            "Compare blotchy leaf asymmetry against both sides of the midrib.",
            "Check young flushes for tiny psyllid insects.",
            "Contact your district horticulture officer or KVK for lab confirmation.",
        ],
    },
    "esca": {
        "affected_parts": "Internal woody vine trunk, cordons, leaves, and ripening grape berries.",
        "impact": "Complex fungal trunk disease causing 'tiger-stripe' leaf necrosis, reduced sugar accumulation, berry spotting, and eventual vine decline.",
        "symptoms": [
            "Interveinal yellow or reddish-brown 'tiger-stripe' bands radiating between green main veins.",
            "Dark purplish-brown speckles ('black measles') on grape berry skins.",
        ],
        "prevention": [
            "Avoid making large pruning cuts during wet weather and protect major wounds promptly.",
            "Prune healthy vines before symptomatic vines and sanitize shears.",
            "Remove dead woody trunks from the vineyard floor.",
        ],
        "treatments": [
            "Cultural: Trunk renewal or careful excision of dead wood guided by viticulture specialists; no single spray cures internal wood rot.",
            "Biological wound care: Trichoderma-based pruning-wound protectants where registered.",
        ],
        "medicines_note": "Foliar sprays cannot penetrate woody trunks to cure Esca. Focus on preventive pruning hygiene.",
        "action_plan": [
            "Tag affected grapevines for observation next season.",
            "Prune infected vines last and disinfect pruning tools.",
            "Consult local viticulture extension specialists (e.g., ICAR-NRC Grapes).",
        ],
    },
    "isariopsis": {
        "affected_parts": "Older mature grapevine leaves during humid late-season periods.",
        "impact": "Causes angular necrotic leaf spotting, premature defoliation, and weakened vine energy reserves for the next fruiting cycle.",
        "symptoms": [
            "Dark reddish-brown to black angular spots bounded by leaf veins.",
            "Yellow halos around coalescing spots causing leaves to curl and drop early.",
        ],
        "prevention": [
            "Train vines for open sunlight penetration and rapid airflow after rain.",
            "Rake and destroy fallen diseased vineyard leaves.",
            "Irrigate via drip instead of overhead wetting.",
        ],
        "treatments": [
            "Cultural: Improve canopy aeration and clear leaf litter.",
            "Organic/Biological: Preventive copper-based protectants or Bacillus subtilis bio-fungicides where authorized.",
            "Conventional reference: Registered grape protectant fungicides guided by regional advisories.",
        ],
        "medicines_note": "Always respect grapevine pre-harvest intervals (PHI) and residue limits.",
        "action_plan": [
            "Inspect lower shaded canes for angular brown spots.",
            "Schedule light canopy thinning for better ventilation.",
            "Consult a local horticulture officer if lesions spread toward fruit clusters.",
        ],
    },
    "leaf scorch": {
        "affected_parts": "Leaf blades, petioles, runners, and occasionally fruit calyxes.",
        "impact": "Dense purplish-brown lesions coalesce to give foliage a burned/scorched look, weakening crown vigor and berry yield.",
        "symptoms": [
            "Numerous small irregular dark purple to reddish-brown spots across upper leaf surfaces.",
            "Centers stay dark (unlike gray-centered leaf spot) and margins turn reddish-brown and crispy.",
        ],
        "prevention": [
            "Space strawberry beds for airflow and mulch with clean straw to stop rain splash.",
            "Water strictly via drip lines in the morning.",
            "Remove older spotted leaves after harvest renovation.",
        ],
        "treatments": [
            "Cultural: Sanitation and avoiding overhead misting are primary controls.",
            "Organic/Biological: Preventive Bacillus subtilis or registered copper protectants.",
            "Conventional reference: Label-approved berry fungicides if pressure threatens flowering crowns.",
        ],
        "medicines_note": "Observe short-harvest berry safety labels and pollinator precautions.",
        "action_plan": [
            "Trim and bag heavily scorched outer leaves without shaking debris onto crowns.",
            "Ensure drip emitters water soil beneath mulch, not leaf surfaces.",
            "Re-check new emerging center leaves in 7 days.",
        ],
    },
    "target spot": {
        "affected_parts": "Mature lower leaves first, progressing up the canopy to stems and fruit.",
        "impact": "Concentric brown lesions cause rapid lower-leaf shedding and sunken lesions on developing tomato fruit.",
        "symptoms": [
            "Small dark brown pinpoints expanding into circular spots with concentric light-brown rings.",
            "Resembles early blight but lesions are often more uniform with light brown centers.",
        ],
        "prevention": [
            "Increase plant spacing, prune lower suckers, and ventilate polyhouses.",
            "Apply mulch and avoid overhead irrigation late in the day.",
            "Rotate solanaceous crops and remove post-harvest residue.",
        ],
        "treatments": [
            "Cultural: Remove heavily affected bottom foliage early.",
            "Biological/Organic: Preventive Trichoderma / Bacillus bio-fungicides or neem-based protectants.",
            "Conventional reference: Registered protectant fungicides rotated by mode-of-action per KVK guidance.",
        ],
        "medicines_note": "Confirm target spot vs. early blight with a local agronomist for best fungicide mode selection.",
        "action_plan": [
            "Prune lower leaves touching soil or mulch.",
            "Check greenhouse humidity and open side vents early in the morning.",
            "Re-scan fresh upper leaves within a week to monitor spread.",
        ],
    },
    "gray leaf spot": {
        "affected_parts": "Lower and middle maize/corn leaf blades between parallel veins.",
        "impact": "Rectangular necrotic lesions cut active photosynthetic area sharply during grain fill, reducing cob size and yield.",
        "symptoms": [
            "Long, narrow, rectangular tan-to-gray lesions strictly bordered by parallel leaf veins.",
            "Lesions expand and merge lengthwise, giving heavily affected leaves a blighted gray appearance.",
        ],
        "prevention": [
            "Choose resistant maize hybrids recommended for your agro-climatic zone.",
            "Practice crop rotation with non-host legumes and manage infected crop residue.",
            "Avoid overly dense planting that traps morning dew.",
        ],
        "treatments": [
            "Cultural: Residue management and resistant hybrids are the most economical defense.",
            "Biological: Preventive beneficial microbial foliar sprays where available.",
            "Conventional reference: Targeted registered foliar fungicides only if upper ear-leaf threshold is exceeded before tasseling/silking.",
        ],
        "medicines_note": "Evaluate severity relative to crop growth stage with a local extension officer before spraying.",
        "action_plan": [
            "Inspect leaves at and immediately below the developing ear.",
            "Note recent foggy/humid nights that promote fungal sporulation.",
            "Document hybrid name for next-season resistance selection.",
        ],
    },
    "cercospora": {
        "affected_parts": "Lower and middle leaf blades between veins.",
        "impact": "Reduces functional leaf area and lowers photosynthetic output under prolonged warm humidity.",
        "symptoms": [
            "Gray-tan rectangular or circular spots bordered by darker margins.",
            "Gradual yellowing and drying of heavily spotted older leaves.",
        ],
        "prevention": [
            "Rotate crops and clear old infected residue.",
            "Ensure good field drainage and airflow between rows.",
            "Use disease-tolerant varieties.",
        ],
        "treatments": [
            "Cultural: Prompt sanitation and balanced fertilization.",
            "Biological/Organic: Trichoderma / Bacillus preventive bio-fungicides.",
            "Conventional reference: Registered protectant fungicides per official crop label.",
        ],
        "medicines_note": "Verify exact crop registration before applying any chemical fungicide.",
        "action_plan": [
            "Scout neighboring plants across multiple rows.",
            "Avoid overhead irrigation during humid evenings.",
            "Consult local extension specialists if upper canopy leaves show lesions.",
        ],
    },
}

DEFAULT_DISEASE_PROFILE: Dict[str, Any] = {
    "affected_parts": "Foliage/leaf tissue highlighted by the AI classification label (requires field confirmation).",
    "impact": "Localized foliar stress can lower photosynthesis and vigor if left unmanaged.",
    "symptoms": [
        "Visible discoloration, spotting, or textural irregularity relative to healthy leaves.",
        "Confirm symptoms across multiple leaves in the same plot before taking large-scale action.",
    ],
    "prevention": [
        "Water at the soil base in the morning rather than overhead at night.",
        "Maintain proper plant spacing for sunlight and ventilation.",
        "Remove severely damaged debris and sanitize pruning tools.",
        "Practice regular crop rotation and soil health testing.",
    ],
    "treatments": [
        "Begin with non-chemical cultural sanitation and careful monitoring.",
        "Consider approved biological/organic protectants where appropriate for your crop.",
        "Confirm with a local agricultural extension officer or Krishi Vigyan Kendra before applying chemical treatments.",
    ],
    "medicines_note": "No specific chemical product or dosage is recommended without confirmed field diagnosis and verified crop-label support.",
    "action_plan": [
        "Capture a second clear daylight photo of both upper and lower leaf surfaces.",
        "Compare against known healthy leaves from the same crop.",
        "Monitor spread over the next 3–5 days and consult a local agronomist if worsening.",
    ],
}


def get_disease_profile(disease_name: str, is_healthy: bool) -> Dict[str, Any]:
    if is_healthy:
        return DISEASE_KNOWLEDGE["healthy"]
    key_lower = disease_name.lower()
    for keyword, profile in DISEASE_KNOWLEDGE.items():
        if keyword != "healthy" and keyword in key_lower:
            return profile
    return DEFAULT_DISEASE_PROFILE


def assess_leaf_tissue_condition(image_quality: Dict[str, Any]) -> Dict[str, Any]:
    """Honest, pixel-measured foliage stress screening for valid real-world leaf photos
    whose exact crop species falls outside the 14 PlantVillage lab classes.
    Never invents a fake crop species (like Apple/Strawberry) or fake pesticide dosage!
    """
    green = float(image_quality.get("green_pixel_pct", 0.0))
    yellow = float(image_quality.get("yellow_pixel_pct", 0.0))
    brown = float(image_quality.get("brown_pixel_pct", 0.0))
    foliage_total = max(green + yellow + brown, 0.1)

    green_share = (green / foliage_total) * 100.0
    yellow_share = (yellow / foliage_total) * 100.0
    brown_share = (brown / foliage_total) * 100.0

    by_id = {m["id"]: m for m in MEDICINES_DATA}

    def pick_meds(ids: List[str]) -> List[Dict[str, Any]]:
        return [
            {
                "id": by_id[mid]["id"],
                "name": by_id[mid]["name"],
                "category": by_id[mid]["category"],
                "active_ingredient": by_id[mid]["active_ingredient"],
                "precautions": by_id[mid]["precautions"],
                "reference": by_id[mid]["reference"],
            }
            for mid in ids
            if mid in by_id
        ]

    if brown >= 3.5 or brown_share >= 8.0:
        return {
            "condition_title": "Visible Leaf Spotting / Browning Stress Pattern",
            "classification": "Visual Stress Detected",
            "affected_parts": f"Leaf blade tissue shows brown/dry spotting areas ({brown:.1f}% brown vs {green:.1f}% green pixels measured).",
            "impact": "Necrotic/brown spots reduce active photosynthesis and commonly indicate early fungal leaf spot/blight, leaf scorch, pest damage, or drought/heat stress.",
            "symptoms": [
                f"Measured brown/necrotic pixel share: {brown_share:.1f}% of detected leaf tissue.",
                f"Measured healthy green pixel share: {green_share:.1f}% of detected leaf tissue.",
                f"Measured yellow/chlorotic pixel share: {yellow_share:.1f}% of detected leaf tissue.",
            ],
            "prevention": [
                "Prune and dispose of heavily browned/dead leaves away from healthy foliage.",
                "Water strictly at the soil root zone in the early morning — avoid wetting leaves late in the day.",
                "Improve spacing and airflow around the plant to reduce prolonged leaf humidity.",
                "Mulch soil lightly to prevent splash-borne fungal spores and retain steady root moisture.",
            ],
            "treatments": [
                "Cultural (First Line): Isolate severely affected leaves and sanitize pruning shears.",
                "Safe Biological/Organic Protection: Preventive Trichoderma viride or Neem oil (Azadirachtin) may help suppress common foliar stresses — follow official product labels.",
                "Chemical Note: Do NOT apply strong synthetic chemical pesticides until the exact crop & disease are confirmed by a local agricultural officer (KVK) or Gemini Vision AI.",
            ],
            "recommended_medicines": pick_meds(["med-trichoderma", "med-neem-oil", "med-cultural-mulch"]),
            "find_shops_keyword": "Trichoderma Neem oil",
            "medicines_note": "Safe general biological/organic protection only — species-specific chemical fungicides require confirmed diagnosis by an agronomist or KVK.",
            "action_plan": [
                "Remove dry/browned damaged leaf sections cleanly and inspect nearby leaves.",
                "Check soil moisture (neither bone-dry nor waterlogged) and sun/heat exposure.",
                "Apply preventive cultural sanitation before considering any chemical spray.",
                "Use 'Find Nearby Medicine Shops' below to locate local agro/bio-input stores, or add GEMINI_API_KEY on Render for exact species naming.",
            ],
        }
    elif yellow >= 5.0 or yellow_share >= 12.0:
        return {
            "condition_title": "Visible Leaf Yellowing / Chlorosis Pattern",
            "classification": "Visual Stress Detected",
            "affected_parts": f"Leaf surface shows noticeable yellowing/chlorosis ({yellow:.1f}% yellow vs {green:.1f}% green pixels measured).",
            "impact": "Chlorosis reduces chlorophyll light absorption and commonly points to nitrogen/iron/micronutrient imbalance, overwatering/root stress, sucking pests, or early viral/fungal pressure.",
            "symptoms": [
                f"Measured yellow/chlorotic pixel share: {yellow_share:.1f}% of detected leaf tissue.",
                f"Measured healthy green pixel share: {green_share:.1f}% of detected leaf tissue.",
                f"Measured brown/necrotic pixel share: {brown_share:.1f}% of detected leaf tissue.",
            ],
            "prevention": [
                "Check root drainage first — overwatering is a very common cause of leaf yellowing.",
                "Inspect the underside of yellow leaves for whiteflies, aphids, or spider mites.",
                "Apply balanced organic compost and consider a simple soil pH / nutrient test.",
            ],
            "treatments": [
                "Cultural: Adjust watering frequency so top 2 cm of soil dries slightly between waterings.",
                "Safe Biological/Organic Support: Cold-pressed Neem oil helps manage sap-sucking vectors; yellow sticky traps monitor whiteflies/aphids.",
                "Nutrient Note: Avoid heavy chemical fertilizer guessing — verify soil pH and NPK needs with your local KVK.",
            ],
            "recommended_medicines": pick_meds(["med-neem-oil", "med-cultural-mulch"]),
            "find_shops_keyword": "Neem oil organic compost",
            "medicines_note": "Safe general vector/cultural care shown — confirm exact species & cause before using chemical treatments.",
            "action_plan": [
                "Inspect leaf undersides closely for tiny pests or webbing.",
                "Check soil drainage and watering schedule.",
                "Remove only fully yellowed older lower leaves if shading airflow.",
                "Add GEMINI_API_KEY on Render if you want exact species-level AI diagnosis for any plant worldwide.",
            ],
        }
    else:
        return {
            "condition_title": "Mostly Green Foliage (Preliminary Tissue Screening)",
            "classification": "Visual Check — Mostly Green",
            "affected_parts": f"Measured leaf tissue appears predominantly green ({green:.1f}% green, {yellow:.1f}% yellow, {brown:.1f}% brown pixels).",
            "impact": "No widespread browning or yellowing dominates the visible leaf pixels, though subtle early lesions outside the 14 trained crops require closer inspection.",
            "symptoms": [
                f"Measured healthy green pixel share: {green_share:.1f}% of detected leaf tissue.",
                f"Measured yellow/chlorotic pixel share: {yellow_share:.1f}% of detected leaf tissue.",
                f"Measured brown/necrotic pixel share: {brown_share:.1f}% of detected leaf tissue.",
            ],
            "prevention": [
                "Continue early-morning root-zone watering and good canopy spacing.",
                "Inspect both upper and lower leaf surfaces once a week for tiny spots or pests.",
                "Maintain balanced organic soil nutrition.",
            ],
            "treatments": [
                "No chemical treatment needed based on visible green tissue coverage.",
                "If subtle spots exist, take a sharper close-up photo in natural daylight and consult a local KVK officer.",
            ],
            "recommended_medicines": pick_meds(["med-cultural-mulch"]),
            "find_shops_keyword": "plant nursery organic compost",
            "medicines_note": "Avoid unnecessary pesticide spraying on predominantly green foliage.",
            "action_plan": [
                "Keep monitoring the plant weekly after rain or humid weather.",
                "Take a tight close-up of any small spot if symptoms worsen.",
                "For exact species identification of non-PlantVillage plants, add a free GEMINI_API_KEY on Render.",
            ],
        }


def get_recommended_medicines(disease_name: str, is_healthy: bool) -> List[Dict[str, Any]]:
    """Return verified matching medicine/protection entries from MEDICINES_DATA."""
    if is_healthy:
        return []
    key = disease_name.lower()
    matches: List[Dict[str, Any]] = []

    if any(k in key for k in ("mosaic", "curl", "virus", "greening")):
        ids = ["med-neem-oil", "med-cultural-mulch"]
    elif "spider mite" in key or "mite" in key:
        ids = ["med-neem-oil", "med-sulfur", "med-cultural-mulch"]
    elif "powdery mildew" in key:
        ids = ["med-sulfur", "med-bicarbonate", "med-neem-oil", "med-bacillus"]
    elif "bacterial" in key:
        ids = ["med-pseudomonas", "med-copper", "med-cultural-mulch"]
    elif "late blight" in key:
        ids = ["med-copper", "med-mancozeb", "med-cultural-mulch"]
    elif "early blight" in key or "target spot" in key or "leaf blight" in key or "septoria" in key or "gray leaf" in key or "cercospora" in key:
        ids = ["med-trichoderma", "med-bacillus", "med-copper", "med-mancozeb"]
    elif "scab" in key or "rust" in key or "black rot" in key or "isariopsis" in key or "leaf scorch" in key or "leaf mold" in key:
        ids = ["med-bacillus", "med-sulfur", "med-copper", "med-cultural-mulch"]
    elif "esca" in key:
        ids = ["med-trichoderma", "med-cultural-mulch"]
    else:
        ids = ["med-trichoderma", "med-neem-oil", "med-cultural-mulch"]

    by_id = {m["id"]: m for m in MEDICINES_DATA}
    for mid in ids:
        if mid in by_id:
            matches.append({
                "id": by_id[mid]["id"],
                "name": by_id[mid]["name"],
                "category": by_id[mid]["category"],
                "active_ingredient": by_id[mid]["active_ingredient"],
                "precautions": by_id[mid]["precautions"],
                "reference": by_id[mid]["reference"],
            })
    return matches


def build_online_references(plant_name: str, disease_name: str, is_healthy: bool) -> Dict[str, Any]:
    """Build direct online Google/extension search links + optional live Wikipedia summary."""
    import json as _json
    import urllib.parse
    import urllib.request

    if is_healthy:
        q = f"{plant_name} plant care guide ICAR TNAU"
        wiki_topic = plant_name
    else:
        q = f"{plant_name} {disease_name} symptoms prevention treatment medicine ICAR"
        wiki_topic = disease_name

    encoded_q = urllib.parse.quote_plus(q)
    links = [
        {"label": "Google Search — Symptoms & Medicines", "url": f"https://www.google.com/search?q={encoded_q}"},
        {"label": "ICAR / TNAU Extension Guidance", "url": f"https://www.google.com/search?q={urllib.parse.quote_plus(f'{plant_name} {disease_name} site:agritech.tnau.ac.in OR site:icar.org.in OR site:extension.umn.edu')}"},
        {"label": "Google Scholar — Research Papers", "url": f"https://scholar.google.com/scholar?q={urllib.parse.quote_plus(f'{plant_name} {disease_name} management')}"},
    ]

    wiki_summary = None
    wiki_url = None
    try:
        search_term = urllib.parse.quote(wiki_topic.replace(" ", "_"))
        req = urllib.request.Request(
            f"https://en.wikipedia.org/api/rest_v1/page/summary/{search_term}",
            headers={"User-Agent": "NanoAIPlantAssistant/1.0 (Educational Project)"},
        )
        with urllib.request.urlopen(req, timeout=3.5) as resp:
            if resp.status == 200:
                payload = _json.loads(resp.read().decode("utf-8"))
                extract = payload.get("extract")
                if extract and len(extract) > 40 and payload.get("type") != "disambiguation":
                    wiki_summary = extract[:380] + ("..." if len(extract) > 380 else "")
                    wiki_url = payload.get("content_urls", {}).get("desktop", {}).get("page")
    except Exception:
        pass

    return {
        "search_links": links,
        "wikipedia_summary": wiki_summary,
        "wikipedia_url": wiki_url,
    }


MEDICINES_DATA: List[Dict[str, Any]] = [
    {
        "id": "med-trichoderma",
        "name": "Trichoderma viride / T. harzianum",
        "category": "Biological",
        "active_ingredient": "Beneficial antagonistic fungi (Trichoderma spp.)",
        "target_crops": "Tomato, Potato, Pepper, Rice, Pulses, Vegetables",
        "target_diseases": "Soil-borne root rot, wilt, damping-off, early foliar suppression",
        "precautions": "Do not mix directly with chemical fungicides. Apply in cool morning/evening hours to moist soil rich in organic matter.",
        "safety_info": "Low human and environmental toxicity; wear basic dust mask when handling dry powder formulations.",
        "reference": "ICAR / TNAU Biological Control Guidelines (follow registered product label for exact formulation rate).",
    },
    {
        "id": "med-pseudomonas",
        "name": "Pseudomonas fluorescens",
        "category": "Biological",
        "active_ingredient": "Beneficial rhizobacterium (Pseudomonas fluorescens)",
        "target_crops": "Rice, Tomato, Banana, Pepper, Medicinal herbs",
        "target_diseases": "Bacterial leaf spot, blast, sheath blight, wilt suppression",
        "precautions": "Store away from direct heat and sunlight. Avoid tank-mixing with copper or bactericide sprays.",
        "safety_info": "Eco-friendly bio-agent safe for beneficial insects and pollinators; follow label expiry date.",
        "reference": "TNAU Agritech Portal — Bio-pesticide Management Reference.",
    },
    {
        "id": "med-neem-oil",
        "name": "Cold-Pressed Neem Oil / Azadirachtin",
        "category": "Organic",
        "active_ingredient": "Azadirachtin (botanical extract from Azadirachta indica)",
        "target_crops": "Tulsi, Tomato, Pepper, Fruit crops, Ornamentals",
        "target_diseases": "Vector control (whiteflies, aphids, mites) & mild powdery mildew suppression",
        "precautions": "Spray during early morning or late evening to avoid leaf burn and protect foraging bees. Patch-test on tender shoots first.",
        "safety_info": "Biodegradable botanical input; avoid direct eye contact and keep out of aquatic ponds during spraying.",
        "reference": "FAO Organic Agriculture & ICAR IPM Botanical Input Reference.",
    },
    {
        "id": "med-bacillus",
        "name": "Bacillus subtilis bio-fungicide",
        "category": "Biological",
        "active_ingredient": "Bacillus subtilis (registered agricultural strain)",
        "target_crops": "Tomato, Grape, Apple, Strawberry, Leafy greens",
        "target_diseases": "Powdery mildew, early blight, leaf mold, Botrytis gray mold (preventive)",
        "precautions": "Most effective when applied preventively before heavy symptom establishment. Ensure full leaf-surface coverage.",
        "safety_info": "Generally low risk with short re-entry interval; always verify country-specific product label.",
        "reference": "UC IPM & OMRI-listed Bio-fungicide Reference.",
    },
    {
        "id": "med-copper",
        "name": "Fixed Copper Protectants (Reference)",
        "category": "Conventional Reference",
        "active_ingredient": "Copper oxychloride or copper hydroxide (verify crop registration)",
        "target_crops": "Tomato, Potato, Grape, Apple, Citrus, Pepper",
        "target_diseases": "Bacterial spot, downy mildew, late blight (preventive), leaf spots",
        "precautions": "Excessive repeated use causes copper accumulation in soil and phytotoxicity in hot weather. Check crop sensitivity and buffer zones.",
        "safety_info": "Wear gloves, eye protection, and respirator per Safety Data Sheet (SDS). Observe official Pre-Harvest Interval (PHI).",
        "reference": "National Pesticide Label & KVK Extension Advisory (NO generic dosage provided — follow official label).",
    },
    {
        "id": "med-sulfur",
        "name": "Wettable Sulfur (Organic/Conventional Reference)",
        "category": "Organic",
        "active_ingredient": "Elemental sulfur (agricultural grade)",
        "target_crops": "Grape, Apple, Mango, Powdery-mildew-prone herbs & vegetables",
        "target_diseases": "Powdery mildew, certain mites, scab suppression",
        "precautions": "DO NOT apply when temperatures exceed 30–32 °C or within 2–3 weeks of horticultural oil sprays (severe leaf burn risk).",
        "safety_info": "Skin and eye irritant; use PPE and avoid drift onto sensitive crops.",
        "reference": "Cornell / UC IPM Guidelines (verify exact crop label before use).",
    },
    {
        "id": "med-bicarbonate",
        "name": "Potassium Bicarbonate",
        "category": "Organic",
        "active_ingredient": "Potassium bicarbonate (agricultural grade)",
        "target_crops": "Tulsi, Squash, Grape, Strawberry, Greenhouse ornamentals",
        "target_diseases": "Powdery mildew contact suppression",
        "precautions": "Does not provide long-lasting residual protection; works on contact and may require follow-up cultural airflow fixes.",
        "safety_info": "Low mammalian toxicity; still follow agricultural product label directions and avoid spraying wilted plants.",
        "reference": "UC IPM Organic Powdery Mildew Management.",
    },
    {
        "id": "med-mancozeb",
        "name": "Broad-Spectrum Protectants (Reference Only)",
        "category": "Conventional Reference",
        "active_ingredient": "Protectant dithiocarbamate fungicides (e.g., Mancozeb — subject to local approval)",
        "target_crops": "Potato, Tomato, Maize, Banana (where legally registered)",
        "target_diseases": "Early blight, late blight, leaf blights, rusts (preventive barrier)",
        "precautions": "Strictly check current national regulatory status (restricted or banned in some jurisdictions). Rotate mode-of-action groups to avoid resistance.",
        "safety_info": "Requires full PPE, strict PHI compliance, and zero drift near water bodies. Always consult a licensed agronomist.",
        "reference": "Official Agricultural Extension Advisory & Registered Product Label Only.",
    },
    {
        "id": "med-cultural-mulch",
        "name": "Cultural Sanitation & Mulching Protocol",
        "category": "Cultural",
        "active_ingredient": "Non-chemical physical barrier (straw/organic mulch, drip lines, sticky traps)",
        "target_crops": "All field, garden, and polyhouse crops",
        "target_diseases": "Reduces splash-borne blights, Septoria, soil-borne pathogens, and insect-vectored viruses",
        "precautions": "Use dry, disease-free mulch material and keep mulch a few centimeters away from tender stems to avoid collar rot.",
        "safety_info": "100% safe for farmers, consumers, pollinators, and soil microbiome.",
        "reference": "FAO Integrated Pest Management (IPM) First-Line Defense.",
    },
]

# Geographical crop-disease reference profiles (NOT fabricated live outbreaks!)
REGIONAL_REFERENCE_DATA: List[Dict[str, Any]] = [
    {
        "id": "reg-coimbatore",
        "region": "Coimbatore, Tamil Nadu",
        "lat": 11.0168,
        "lng": 76.9558,
        "zone": "Western Agro-Climatic Zone",
        "major_crops": ["Tomato", "Banana", "Coconut", "Turmeric", "Maize"],
        "common_seasonal_risks": [
            "Tomato Early Blight & Leaf Curl Virus (post-monsoon humidity / whitefly season)",
            "Banana Sigatoka Leaf Spot (northeast monsoon months)",
            "Maize Fall Armyworm / Leaf Blight risk during humid spells",
        ],
        "climate_profile": "Semi-arid to sub-humid; moderate rainfall during NE & SW monsoons.",
        "advisory_source": "TNAU Coimbatore Agro-Climatic Reference Profile (Static Educational Data — Not Live Outbreak)",
        "risk_level": "Moderate",
    },
    {
        "id": "reg-nilgiris",
        "region": "The Nilgiris (Ooty), Tamil Nadu",
        "lat": 11.4102,
        "lng": 76.6950,
        "zone": "Hilly High-Altitude Zone",
        "major_crops": ["Potato", "Carrot", "Cabbage", "Tea"],
        "common_seasonal_risks": [
            "Potato Late Blight (high risk during cool misty months, Jun–Nov)",
            "Foliar fungal spots under prolonged dew and fog",
        ],
        "climate_profile": "Cool, high-humidity highland climate ideal for late blight sporulation.",
        "advisory_source": "CPRS/TNAU Highland Potato Reference Profile (Static Educational Data)",
        "risk_level": "Elevated",
    },
    {
        "id": "reg-nashik",
        "region": "Nashik, Maharashtra",
        "lat": 19.9975,
        "lng": 73.7898,
        "zone": "Western Maharashtra Horticultural Belt",
        "major_crops": ["Grape", "Onion", "Tomato", "Pomegranate"],
        "common_seasonal_risks": [
            "Grape Downy Mildew & Powdery Mildew (unseasonal rain & cool nights)",
            "Grape Black Rot & Anthracnose during wet vegetative growth",
            "Tomato Late/Early Blight during winter fog",
        ],
        "climate_profile": "Warm semi-arid plateau with distinct dry winters and monsoon rains.",
        "advisory_source": "ICAR-NRC Grapes Educational Reference (Static Data)",
        "risk_level": "Moderate",
    },
    {
        "id": "reg-bengaluru",
        "region": "Bengaluru Rural / Kolar, Karnataka",
        "lat": 13.1362,
        "lng": 78.1292,
        "zone": "Eastern Dry Zone",
        "major_crops": ["Tomato", "Capsicum", "Mango", "Ragi"],
        "common_seasonal_risks": [
            "Tomato Yellow Leaf Curl Virus & Late Blight",
            "Capsicum Bacterial Spot in high-density polyhouses",
        ],
        "climate_profile": "Mild elevated plateau; bimodal rainfall favoring protected cultivation.",
        "advisory_source": "UAS Bengaluru / IIHR Reference Profile (Static Educational Data)",
        "risk_level": "Moderate",
    },
    {
        "id": "reg-ludhiana",
        "region": "Ludhiana, Punjab",
        "lat": 30.9010,
        "lng": 75.8573,
        "zone": "Indo-Gangetic Irrigated Plain",
        "major_crops": ["Wheat", "Rice (Paddy)", "Potato", "Maize"],
        "common_seasonal_risks": [
            "Rice Bacterial Leaf Blight & Sheath Blight (kharif humidity)",
            "Wheat Yellow Rust (cool foggy winters, Dec–Feb)",
            "Potato Early/Late Blight (late winter)",
        ],
        "climate_profile": "Sub-tropical continental with cold foggy winters and hot humid monsoons.",
        "advisory_source": "PAU Ludhiana Reference Profile (Static Educational Data)",
        "risk_level": "Moderate",
    },
    {
        "id": "reg-wayanad",
        "region": "Wayanad, Kerala",
        "lat": 11.6854,
        "lng": 76.1320,
        "zone": "Western Ghats High-Rainfall Zone",
        "major_crops": ["Pepper", "Coffee", "Banana", "Cardamom"],
        "common_seasonal_risks": [
            "Quick Wilt (Phytophthora) in Black Pepper during heavy SW monsoon",
            "Banana Sigatoka & Leaf Spots under persistent wetness",
        ],
        "climate_profile": "High rainfall, dense canopy humidity, acidic laterite soils.",
        "advisory_source": "KAU / IISR Spice Crop Reference (Static Educational Data)",
        "risk_level": "Elevated",
    },
    {
        "id": "reg-guntur",
        "region": "Guntur, Andhra Pradesh",
        "lat": 16.3067,
        "lng": 80.4365,
        "zone": "Krishna Delta Zone",
        "major_crops": ["Chili (Pepper)", "Cotton", "Rice", "Tobacco"],
        "common_seasonal_risks": [
            "Chili Leaf Curl Complex (thrips & mites vector pressure)",
            "Anthracnose / Die-back in humid picking season",
        ],
        "climate_profile": "Warm coastal-influenced delta with high kharif/rabi cropping intensity.",
        "advisory_source": "ANGRAU Reference Profile (Static Educational Data)",
        "risk_level": "Moderate",
    },
    {
        "id": "reg-shimla",
        "region": "Shimla, Himachal Pradesh",
        "lat": 31.1048,
        "lng": 77.1734,
        "zone": "Temperate Himalayan Zone",
        "major_crops": ["Apple", "Potato", "Stone Fruits"],
        "common_seasonal_risks": [
            "Apple Scab (spring rains after bud-break)",
            "Apple Powdery Mildew & Cedar Rust",
        ],
        "climate_profile": "Temperate mountain climate with winter chill and rainy spring periods.",
        "advisory_source": "Dr. YSP UHF Solan Orchard Reference (Static Educational Data)",
        "risk_level": "Elevated",
    },
]

# Demonstration baseline for the PPT's Nano-enabled Sensor Data path (explicitly labeled demo!)
DEMO_SENSOR_HISTORY: List[Dict[str, Any]] = [
    {"recorded_at": "06:00", "soil_moisture": 62.4, "temperature": 21.8, "humidity": 78.2, "soil_ph": 6.5, "light_lux": 180, "node_id": "NANO-NODE-01", "is_demo": 1},
    {"recorded_at": "09:00", "soil_moisture": 58.9, "temperature": 25.4, "humidity": 68.5, "soil_ph": 6.4, "light_lux": 620, "node_id": "NANO-NODE-01", "is_demo": 1},
    {"recorded_at": "12:00", "soil_moisture": 51.2, "temperature": 30.1, "humidity": 54.0, "soil_ph": 6.5, "light_lux": 940, "node_id": "NANO-NODE-01", "is_demo": 1},
    {"recorded_at": "15:00", "soil_moisture": 44.6, "temperature": 31.7, "humidity": 51.2, "soil_ph": 6.6, "light_lux": 810, "node_id": "NANO-NODE-01", "is_demo": 1},
    {"recorded_at": "18:00", "soil_moisture": 49.5, "temperature": 27.9, "humidity": 63.4, "soil_ph": 6.5, "light_lux": 310, "node_id": "NANO-NODE-01", "is_demo": 1},
    {"recorded_at": "21:00", "soil_moisture": 54.8, "temperature": 24.1, "humidity": 72.8, "soil_ph": 6.5, "light_lux": 40, "node_id": "NANO-NODE-01", "is_demo": 1},
]


def assess_sensor_stress(moisture: float, temp: float, humidity: float, ph: float) -> Dict[str, Any]:
    """Rule-based AI-assisted environmental plant stress assessment from nano-sensor readings."""
    score = 0
    factors: List[str] = []

    if moisture < 30:
        score += 35
        factors.append("Low soil moisture — drought stress risk; schedule root-zone drip irrigation.")
    elif moisture < 42:
        score += 15
        factors.append("Moderately dry soil — monitor crop turgor closely.")
    elif moisture > 80:
        score += 25
        factors.append("High soil moisture — waterlogging & root-rot risk; check field drainage.")

    if temp > 34:
        score += 30
        factors.append("High ambient temperature — heat stress & blossom drop risk.")
    elif temp < 12:
        score += 20
        factors.append("Low temperature — slowed growth; monitor frost/chilling stress.")

    if humidity > 82:
        score += 25
        factors.append("High canopy humidity (>82%) — elevated fungal blight & mildew risk.")
    elif humidity < 35:
        score += 12
        factors.append("Low humidity — elevated evapotranspiration and spider mite risk.")

    if ph < 5.5 or ph > 7.8:
        score += 20
        factors.append(f"Sub-optimal soil pH ({ph:.1f}) — nutrient lockup risk; consider soil amendment testing.")

    score = min(score, 100)
    if score >= 55:
        level = "High Stress"
        summary = "Multiple environmental thresholds are out of range. Prioritize immediate corrective field action."
    elif score >= 25:
        level = "Moderate Stress"
        summary = "Mild environmental stress detected. Adjust irrigation, ventilation, or preventive scouting."
    else:
        level = "Optimal"
        summary = "Environmental conditions are balanced and favorable for healthy crop growth."

    return {
        "stress_score": score,
        "stress_level": level,
        "summary": summary,
        "factors": factors if factors else ["All core soil and micro-climate indicators are within optimal agronomic ranges."],
    }
