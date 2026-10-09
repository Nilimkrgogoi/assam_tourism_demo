"""
Official Events & Festivals Service
Assam Tourism Development Corporation (ATDC) & Department of Tourism, Govt of Assam
Provides curated upcoming and flagship events, concerts, and cultural festivals organized by Assam Tourism.
"""
from typing import List, Dict, Optional, Any

ALL_EVENTS: List[Dict[str, Any]] = [
    {
        "id": 1,
        "title": "Rongali Bihu Mega Cultural Extravaganza & Live Concerts",
        "category": "Concert & Cultural Extravaganza",
        "category_code": "concert",
        "district_id": 20, # Kamrup Metro
        "district_name": "Kamrup Metropolitan",
        "venue": "Sarusajai Stadium & Khanapara Cultural Grounds, Guwahati",
        "dates": "April 13 – 16, 2026",
        "month": "APR",
        "day": "13-16",
        "status": "Upcoming Flagship",
        "organizer": "Assam Tourism Development Corporation (ATDC)",
        "description": "Assam's grandest annual spring festival celebrating Rongali Bihu. Features world-record Guinness scale Bihu dance showcases, headline live musical concerts by renowned Assamese rock & folk icons including Papon and Zubeen Garg, multi-ethnic indigenous food pavilions, handloom fashion runways, and traditional sports.",
        "highlights": [
            "Headline live open-air concerts by Papon & Zubeen Garg",
            "Mega 10,000-dancer Bihu dance extravaganza",
            "Ethnic Food Carnival with 50+ indigenous community cuisines",
            "Traditional handloom, textile & craft market"
        ],
        "artists": ["Papon & The East India Company", "Zubeen Garg Live", "Classical Sattriya Ensembles", "Folk Fusion Troops"],
        "entry_type": "Free General Admission / VIP Passes Available",
        "ticket_price": "Free (VIP Pass ₹ 500)",
        "image_url": "/static/images/bihu_dance.jpg",
        "schedule": "Gates open 4:00 PM | Concerts begin 6:30 PM nightly"
    },
    {
        "id": 2,
        "title": "Brahmaputra River Music Festival & Carnival",
        "category": "River Music Festival & Concert",
        "category_code": "concert",
        "district_id": 20, # Kamrup Metro
        "district_name": "Kamrup Metropolitan",
        "venue": "Sonaram Riverfront Field, Bharalumukh, Guwahati",
        "dates": "January 18 – 21, 2026",
        "month": "JAN",
        "day": "18-21",
        "status": "Annual Festival",
        "organizer": "Assam Tourism & Inland Waterways",
        "description": "An open-air winter carnival on the sands of the mighty Brahmaputra River. Features two open-air stages hosting indie rock bands, classical violin & flute fusion concerts, hot air balloon rides, traditional river boat races, beach volleyball, and mesmerizing water fountain laser projection shows.",
        "highlights": [
            "Dual riverside music stages (Indie Rock & Folk Fusion)",
            "Hot air ballooning & river paragliding over Brahmaputra",
            "Spectacular illuminated boat parade at sunset",
            "Sand sculpture art competition & artisan bazaar"
        ],
        "artists": ["Soulmate (Blues)", "Lucid Recess", "Brahmaputra Folk Collective", "DJ Sunburn River Lounge"],
        "entry_type": "Free Entry",
        "ticket_price": "Free Entry (Adventure activities ticketed)",
        "image_url": "/static/images/river.jpg",
        "schedule": "11:00 AM to 10:30 PM Daily"
    },
    {
        "id": 3,
        "title": "Falcon Rock & Adventure Music Festival",
        "category": "Rock Concert & Eco-Adventure",
        "category_code": "concert",
        "district_id": 35, # West Karbi Anglong / Dima Hasao border
        "district_name": "West Karbi Anglong",
        "venue": "Kopili River Golf Greens, Umrangso",
        "dates": "October 28 – 31, 2026",
        "month": "OCT",
        "day": "28-31",
        "status": "Annual Festival",
        "organizer": "Dima Hasao Tourism Council & Assam Tourism",
        "description": "A premier eco-music festival celebrating the incredible annual roosting of millions of migratory Amur Falcons in the rolling hills of Umrangso. Experience electrifying rock concerts under mountain skies, lakeside camping, trekking, paramotoring, and acoustic campfire sessions.",
        "highlights": [
            "Headlining rock bands from Meghalaya, Nagaland & Assam",
            "Amur Falcon birdwatching guided dawn trails",
            "Lakeside alpine camping & bonfire acoustic sets",
            "Paramotoring & speed boating on Kopili Lake"
        ],
        "artists": ["Alobo Naga & The Band", "Polar Lights", "Giraffe", "Tribal Folk Fusion Ensembles"],
        "entry_type": "Season Festival Pass",
        "ticket_price": "₹ 300 / Day (Camping extra)",
        "image_url": "/static/images/homestay_hills.jpg",
        "schedule": "2:00 PM to 11:00 PM Daily"
    },
    {
        "id": 4,
        "title": "Dihing Patkai Rainforest Festival",
        "category": "Rainforest Eco-Carnival & Concert",
        "category_code": "eco",
        "district_id": 33, # Tinsukia
        "district_name": "Tinsukia",
        "venue": "Lekhapani Cultural Complex, Margherita",
        "dates": "February 7 – 10, 2026",
        "month": "FEB",
        "day": "07-10",
        "status": "Annual Festival",
        "organizer": "Assam Tourism & Tinsukia District Administration",
        "description": "Celebrated in the heart of Upper Assam's rainforest region, the festival showcases the virgin biodiversity of Dehing Patkai National Park. Features acoustic forest concerts, tea garden cycling expeditions, Singpho and Tai-Phake tribal ethnic food festivals, and heritage steam train joyrides.",
        "highlights": [
            "Acoustic rainforest musical nights",
            "Heritage vintage steam train ride on historic coal lines",
            "Authentic Singpho and Tangsa bamboo cuisine stalls",
            "Guided canopy walks into Dehing Patkai National Park"
        ],
        "artists": ["Joi Barua Band", "Indigenous Tai-Phake Cultural Group", "Chayanika Folk Choir"],
        "entry_type": "Free Public Access",
        "ticket_price": "Free Entry",
        "image_url": "/static/images/homestay_tea.jpg",
        "schedule": "10:00 AM to 9:30 PM Daily"
    },
    {
        "id": 5,
        "title": "Majuli Music & Heritage Festival",
        "category": "Folk & Classical Heritage Concert",
        "category_code": "culture",
        "district_id": 25, # Majuli
        "district_name": "Majuli",
        "venue": "Garamur Cultural Grounds, Majuli River Island",
        "dates": "November 21 – 24, 2026",
        "month": "NOV",
        "day": "21-24",
        "status": "Annual Cultural Gala",
        "organizer": "Majuli Cultural Board & Assam Tourism",
        "description": "Set on the world's largest river island, this serene musical gathering combines classical Sattriya dance, spiritual Borgeet recitals, and modern acoustic folk fusion under starlit river skies. Includes live theatrical mask performances from Samaguri Satra and Mishing tribal cultural evenings.",
        "highlights": [
            "Classical Sattriya dance and Ankiya Bhaona recitals",
            "Acoustic folk fusion by Northeast indie artists",
            "Hands-on traditional mask-making masterclasses",
            "Sunset boat cruise on Brahmaputra backwaters"
        ],
        "artists": ["Guru Bhabananda Barbayan Troupe", "Sattriya Music Collective", "Folk Sutra"],
        "entry_type": "Free Cultural Undertaking",
        "ticket_price": "Free Entry",
        "image_url": "/static/images/homestay_bamboo.jpg",
        "schedule": "3:00 PM to 10:00 PM Daily"
    },
    {
        "id": 6,
        "title": "Kaziranga Wildlife Eco-Festival & Musical Evening",
        "category": "Wildlife Celebration & Concert",
        "category_code": "wildlife",
        "district_id": 15, # Golaghat
        "district_name": "Golaghat",
        "venue": "Central Range Kohora Event Grounds, Kaziranga",
        "dates": "March 5 – 8, 2026",
        "month": "MAR",
        "day": "05-08",
        "status": "Annual Celebration",
        "organizer": "Assam Forest Dept & Assam Tourism",
        "description": "A magnificent conservation and cultural festival held at the threshold of world-famous Kaziranga National Park. Highlights include elephant health rallies, wildlife photography masterclasses, Jhumur tea-tribe dance concerts, and evening musical concerts celebrating conservation heroes.",
        "highlights": [
            "Evening musical concerts by popular regional folk singers",
            "Wildlife film screenings and photo exhibitions",
            "Jhumur tea tribe dance troupes with live dhol-mandar",
            "Conservation workshops & naturalist safaris"
        ],
        "artists": ["Kalpana Patowary (Folk Fusion)", "Karbi Folk Troupe", "Kaziranga Ranger Band"],
        "entry_type": "Free Public Entry",
        "ticket_price": "Free Entry",
        "image_url": "/static/images/rhino.jpg",
        "schedule": "4:00 PM to 9:30 PM Daily"
    },
    {
        "id": 7,
        "title": "Assam Tea Festival & Planters' Musical Soirée",
        "category": "Heritage Festival & Concert",
        "category_code": "tea",
        "district_id": 18, # Jorhat
        "district_name": "Jorhat",
        "venue": "Jorhat Gymkhana Club & Tocklai Grounds",
        "dates": "December 12 – 15, 2026",
        "month": "DEC",
        "day": "12-15",
        "status": "Winter Heritage Gala",
        "organizer": "Assam Tourism Development Corporation (ATDC)",
        "description": "Celebrates Assam's world-famous tea heritage in the tea capital of Jorhat. Featuring high-tea tastings from 100 historical estates, a vintage car rally, an 18-hole golf tournament, and black-tie evening classical piano, jazz, and violin musical concerts on colonial clubhouse lawns.",
        "highlights": [
            "Evening jazz, acoustic & orchestral lawn concerts",
            "Exclusive single-estate orthodox tea tastings",
            "Jorhat Gymkhana Club 18-hole golf championship",
            "Vintage colonial planter banquet & local crafts"
        ],
        "artists": ["The Shillong Chamber Choir", "Assam Symphony Strings", "Jazz Conclave"],
        "entry_type": "Public Entry with Registered Passes",
        "ticket_price": "Free Registration (Banquet Passes ₹ 750)",
        "image_url": "/static/images/tea.jpg",
        "schedule": "11:00 AM to 10:00 PM Daily"
    },
    {
        "id": 8,
        "title": "Jonbeel Mela Historic Barter Fair & Folk Festival",
        "district_id": 26, # Morigaon
        "district_name": "Morigaon",
        "title": "Jonbeel Mela Barter Fair & Community Concerts",
        "category": "Indigenous Community Folk Festival",
        "category_code": "culture",
        "venue": "Dayang Belguri Lake, Jagiroad",
        "dates": "January 16 – 18, 2026",
        "month": "JAN",
        "day": "16-18",
        "status": "Historic Living Heritage",
        "organizer": "Gova Deo Raja Traditional Council & Assam Tourism",
        "description": "One of the last surviving historic barter-system fairs in the world! Hill tribes from Karbi Anglong and Khasi hills descend to exchange hill ginger, turmeric, and herbs for fish and rice with plains communities. Features sacred community fire ceremonies, Tiwa tribal dance contests, and nocturnal folk singing circles.",
        "highlights": [
            "Centuries-old barter exchange system with zero currency",
            "Royal court assembly of the Gova Deo Raja King",
            "Tiwa, Karbi & Lalung traditional folk dance concerts",
            "Grand community lake feast and campfire gatherings"
        ],
        "artists": ["Tiwa Tribal Music Guild", "Gova Cultural Ensembles", "Assam Folk Artists"],
        "entry_type": "Free Community Event",
        "ticket_price": "Free Public Access",
        "image_url": "/static/images/homestay_river.jpg",
        "schedule": "All Day (Starts dawn at sunrise)"
    }
]

def get_all_events() -> List[Dict[str, Any]]:
    return ALL_EVENTS

def get_event_by_id(event_id: int) -> Optional[Dict[str, Any]]:
    for e in ALL_EVENTS:
        if e["id"] == event_id:
            return e
    return None

def get_events(
    event_type: Optional[str] = None,
    district_id: Optional[int] = None,
    query_str: Optional[str] = None
) -> List[Dict[str, Any]]:
    results = ALL_EVENTS

    if district_id:
        results = [e for e in results if e["district_id"] == district_id]

    if event_type and event_type.lower() != "all":
        et = event_type.lower().strip()
        results = [
            e for e in results
            if e.get("category_code") == et
        ]

    if query_str:
        q = query_str.lower().strip()
        results = [
            e for e in results
            if q in e["title"].lower()
            or q in e["venue"].lower()
            or q in e["district_name"].lower()
            or q in e["description"].lower()
            or any(q in a.lower() for a in e.get("artists", []))
            or any(q in h.lower() for h in e.get("highlights", []))
        ]

    return results

def create_event(data: Dict[str, Any]) -> Dict[str, Any]:
    next_id = max([e["id"] for e in ALL_EVENTS], default=0) + 1
    new_event = {
        "id": next_id,
        "title": data.get("title", "Official Assam Tourism Event"),
        "category": data.get("category", "Cultural Festival"),
        "category_code": data.get("category_code", "culture"),
        "district_id": int(data.get("district_id", 15)),
        "district_name": data.get("district_name", "Assam"),
        "venue": data.get("venue", "District Stadium / Grounds"),
        "dates": data.get("dates", "Upcoming 2026"),
        "month": (data.get("month") or "NOV").upper()[:3],
        "day": data.get("day", "15-18"),
        "status": data.get("status", "Official DTO Event"),
        "organizer": data.get("organizer") or f"District Tourism Office (DTO), {data.get('district_name', 'Assam')}",
        "description": data.get("description", "Official event organized under the Assam Tourism Act 2024."),
        "highlights": data.get("highlights") if isinstance(data.get("highlights"), list) else [h.strip() for h in str(data.get("highlights", "")).split(",") if h.strip()] or ["Official District Event"],
        "artists": data.get("artists") if isinstance(data.get("artists"), list) else [a.strip() for a in str(data.get("artists", "")).split(",") if a.strip()] or ["Local Assamese Artists"],
        "entry_type": data.get("entry_type", "Public Entry"),
        "ticket_price": data.get("ticket_price", "Free Public Entry"),
        "image_url": data.get("image_url") or "/static/images/bihu_dance.jpg",
        "schedule": data.get("schedule", "Gates open 10:00 AM Daily")
    }
    ALL_EVENTS.insert(0, new_event)
    return new_event

def delete_event(event_id: int) -> bool:
    for i, e in enumerate(ALL_EVENTS):
        if e["id"] == event_id:
            ALL_EVENTS.pop(i)
            return True
    return False
