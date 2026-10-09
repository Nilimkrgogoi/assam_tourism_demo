from sqlalchemy.orm import Session
from app.database.session import engine, SessionLocal
from app.database.base import Base
from app.core.security import get_password_hash
from app.models import (
    District,
    User,
    Officer,
    Guide,
    GuidePackage,
    Property,
    Booking,
    Grievance,
    Review,
    Notification
)

# All 35 official administrative districts of Assam
ASSAM_35_DISTRICTS = [
    ("baksa", "Baksa", "Mushalpur", "District Tourism Office, Baksa (Mushalpur)"),
    ("bajali", "Bajali", "Pathsala", "District Tourism Office, Bajali (Pathsala)"),
    ("barpeta", "Barpeta", "Barpeta", "District Tourism Office, Barpeta"),
    ("biswanath", "Biswanath", "Biswanath Chariali", "District Tourism Office, Biswanath"),
    ("bongaigaon", "Bongaigaon", "Bongaigaon", "District Tourism Office, Bongaigaon"),
    ("cachar", "Cachar", "Silchar", "District Tourism Office, Cachar (Silchar)"),
    ("charaideo", "Charaideo", "Sonari", "District Tourism Office, Charaideo (Sonari)"),
    ("chirang", "Chirang", "Kajalgon", "District Tourism Office, Chirang"),
    ("darrang", "Darrang", "Mangaldai", "District Tourism Office, Darrang (Mangaldai)"),
    ("dhemaji", "Dhemaji", "Dhemaji", "District Tourism Office, Dhemaji"),
    ("dhubri", "Dhubri", "Dhubri", "District Tourism Office, Dhubri"),
    ("dibrugarh", "Dibrugarh", "Dibrugarh", "District Tourism Office, Dibrugarh"),
    ("dima-hasao", "Dima Hasao", "Haflong", "District Tourism Office, Dima Hasao (Haflong)"),
    ("goalpara", "Goalpara", "Goalpara", "District Tourism Office, Goalpara"),
    ("golaghat", "Golaghat", "Golaghat", "District Tourism Office, Golaghat (Kaziranga)"),
    ("hailakandi", "Hailakandi", "Hailakandi", "District Tourism Office, Hailakandi"),
    ("hojai", "Hojai", "Hojai", "District Tourism Office, Hojai"),
    ("jorhat", "Jorhat", "Jorhat", "District Tourism Office, Jorhat (Tea Country)"),
    ("kamrup", "Kamrup", "Amingaon", "District Tourism Office, Kamrup Rural (Amingaon)"),
    ("kamrup-metro", "Kamrup Metropolitan", "Guwahati", "District Tourism Office, Kamrup Metropolitan (Guwahati)"),
    ("karbi-anglong", "Karbi Anglong", "Diphu", "District Tourism Office, Karbi Anglong (Diphu)"),
    ("karimganj", "Karimganj", "Karimganj", "District Tourism Office, Karimganj"),
    ("kokrajhar", "Kokrajhar", "Kokrajhar", "District Tourism Office, Kokrajhar"),
    ("lakhimpur", "Lakhimpur", "North Lakhimpur", "District Tourism Office, Lakhimpur"),
    ("majuli", "Majuli", "Garamur", "District Tourism Office, Majuli (River Island)"),
    ("morigaon", "Morigaon", "Morigaon", "District Tourism Office, Morigaon"),
    ("nagaon", "Nagaon", "Nagaon", "District Tourism Office, Nagaon"),
    ("nalbari", "Nalbari", "Nalbari", "District Tourism Office, Nalbari"),
    ("sivasagar", "Sivasagar", "Sivasagar", "District Tourism Office, Sivasagar (Ahom Kingdom)"),
    ("sonitpur", "Sonitpur", "Tezpur", "District Tourism Office, Sonitpur (Tezpur)"),
    ("south-salmara", "South Salmara-Mankachar", "Hatsingimari", "District Tourism Office, South Salmara"),
    ("tamulpur", "Tamulpur", "Tamulpur", "District Tourism Office, Tamulpur"),
    ("tinsukia", "Tinsukia", "Tinsukia", "District Tourism Office, Tinsukia"),
    ("udalguri", "Udalguri", "Udalguri", "District Tourism Office, Udalguri"),
    ("west-karbi-anglong", "West Karbi Anglong", "Hamren", "District Tourism Office, West Karbi Anglong")
]

def init_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_data(db)
    finally:
        db.close()

def seed_data(db: Session):
    # 1. Seed All 35 Districts
    if db.query(District).count() == 0:
        for code, name, hq, office in ASSAM_35_DISTRICTS:
            dist = District(code=code, name=name, headquarters=hq, dto_office_name=office)
            db.add(dist)
        db.commit()

    district_map = {d.code: d for d in db.query(District).all()}

    # 2. Seed Default Users across all Roles
    if db.query(User).count() == 0:
        hashed_pwd = get_password_hash("Assam@2024")

        # Tourist: Arjun Sharma (District is None / outstation)
        u_tourist = User(
            email="tourist@example.com",
            hashed_password=hashed_pwd,
            full_name="Arjun Sharma",
            phone="+91 98765 43210",
            role="tourist",
            district_id=None,
            is_active=True,
            is_verified=True
        )
        db.add(u_tourist)

        # Guide: Manabendra Saikia (Golaghat)
        dist_glg = district_map.get("golaghat")
        u_guide = User(
            email="guide@example.com",
            hashed_password=hashed_pwd,
            full_name="Manabendra Saikia",
            phone="+91 94350 88776",
            role="guide",
            district_id=dist_glg.id if dist_glg else None,
            is_active=True,
            is_verified=True
        )
        db.add(u_guide)

        # Property Owner: Bipul Saikia (Golaghat)
        u_owner = User(
            email="owner@example.com",
            hashed_password=hashed_pwd,
            full_name="Bipul Saikia",
            phone="+91 94350 12345",
            role="property_owner",
            district_id=dist_glg.id if dist_glg else None,
            is_active=True,
            is_verified=True
        )
        db.add(u_owner)

        # DTO Golaghat
        u_dto_glg = User(
            email="dto.golaghat@assam.gov.in",
            hashed_password=hashed_pwd,
            full_name="DTO Golaghat Office",
            phone="+91 3776 262100",
            role="dto",
            district_id=dist_glg.id if dist_glg else None,
            is_active=True,
            is_verified=True
        )
        db.add(u_dto_glg)

        # DTO Majuli
        dist_maj = district_map.get("majuli")
        u_dto_maj = User(
            email="dto.majuli@assam.gov.in",
            hashed_password=hashed_pwd,
            full_name="DTO Majuli Office",
            phone="+91 3775 274400",
            role="dto",
            district_id=dist_maj.id if dist_maj else None,
            is_active=True,
            is_verified=True
        )
        db.add(u_dto_maj)

        # DTO Kamrup Metropolitan
        dist_kmr = district_map.get("kamrup-metro")
        u_dto_kmr = User(
            email="dto.kamrup@assam.gov.in",
            hashed_password=hashed_pwd,
            full_name="DTO Kamrup Metropolitan Office",
            phone="+91 361 2547102",
            role="dto",
            district_id=dist_kmr.id if dist_kmr else None,
            is_active=True,
            is_verified=True
        )
        db.add(u_dto_kmr)

        # Admin
        u_admin = User(
            email="admin@assamtourism.gov.in",
            hashed_password=hashed_pwd,
            full_name="Directorate of Tourism, Dispur",
            phone="+91 361 2542748",
            role="admin",
            district_id=dist_kmr.id if dist_kmr else None,
            is_active=True,
            is_verified=True
        )
        db.add(u_admin)

        # Super Admin
        u_superadmin = User(
            email="superadmin@assamtourism.gov.in",
            hashed_password=hashed_pwd,
            full_name="Chief Executive / Super Administrator",
            phone="+91 361 2237000",
            role="super_admin",
            district_id=None, # Global state jurisdiction
            is_active=True,
            is_verified=True
        )
        db.add(u_superadmin)
        db.commit()

        # Seed Officers
        if dist_glg:
            db.add(Officer(user_id=u_dto_glg.id, district_id=dist_glg.id, designation="District Tourism Officer (Golaghat)", office_phone="+91 3776 262100", jurisdiction="Golaghat & Kaziranga Tourism Circle"))
        if dist_maj:
            db.add(Officer(user_id=u_dto_maj.id, district_id=dist_maj.id, designation="District Tourism Officer (Majuli)", office_phone="+91 3775 274400", jurisdiction="Majuli River Island Cultural Reserve"))
        if dist_kmr:
            db.add(Officer(user_id=u_dto_kmr.id, district_id=dist_kmr.id, designation="District Tourism Officer (Kamrup Metro)", office_phone="+91 361 2547102", jurisdiction="Greater Guwahati Tourism Area"))
        db.commit()

        # Seed Guide Profile for Manabendra Saikia (Second PDF Section 2)
        g_profile = Guide(
            user_id=u_guide.id,
            district_id=dist_glg.id if dist_glg else 1,
            full_name="Manabendra Saikia",
            dob="1988-04-14",
            gender="Male",
            address="Kohora Range Road, Kaziranga",
            pin_code="785609",
            identity_type="Aadhaar",
            registration_number="ASM-GUIDE-2024-GLG-008",
            languages="English, Assamese, Hindi, German",
            experience_years=8,
            areas_covered="Kaziranga National Park, Bagori, Kohora, Agoratoli",
            specialization="Wildlife & One-Horned Rhino Safari Naturalist",
            status="approved",
            is_verified=True
        )
        db.add(g_profile)
        db.commit()

        # Seed Guide Packages (Second PDF Section 2.D-G)
        pkg_1 = GuidePackage(
            guide_id=g_profile.id,
            district_id=dist_glg.id if dist_glg else 1,
            package_name="Kaziranga One-Horned Rhino & Elephant Dawn Safari",
            destination="Kaziranga National Park (Central & Western Ranges)",
            duration="2 Days / 1 Night",
            start_point="Bagori Range Gate",
            end_point="Kohora Tourist Lodge",
            min_tourists=1,
            max_tourists=6,
            description="Guided dawn 4x4 open-jeep safari through Bagori & Kohora ranges. Includes Rhino tracking, elephant grassland trails, bird documentation, and traditional Karbi ethnic meal.",
            activities_included="4x4 Open Jeep Safaris, Elephant Grassland Trail, Birdwatching List, Photography Coaching",
            places_covered="Bagori Western Range, Kohora Central Range, Donga View Point",
            price_per_person=2400,
            inclusions="Forest entry permits, certified naturalist guide fee, 4x4 open jeep with fuel, bottled water",
            exclusions="Personal camera lens fee, lodging, meals not specified",
            cancellation_policy="Full refund up to 72 hours prior to scheduled departure.",
            activity_type="Wildlife Safari & Naturalist Trail",
            required_age="All age groups welcome",
            safety_instructions="Follow forest department code of conduct. Maintain silence near wildlife.",
            emergency_contact="+91 94350 88776",
            image_url="https://commons.wikimedia.org/wiki/Special:FilePath/Great-Indian-one-horned-rhinoceros-at-Kaziranga-national-park-in-Assam-India.jpg",
            status="approved",
            official_license_number="ASM-GUIDE-2024-GLG-008",
            rating=4.95,
            reviews_count=89
        )
        db.add(pkg_1)

        dist_majuli = district_map.get("majuli")
        pkg_2 = GuidePackage(
            guide_id=g_profile.id,
            district_id=dist_majuli.id if dist_majuli else 1,
            package_name="Majuli Satra Living Heritage & Bamboo Mask-Making Trail",
            destination="Majuli River Island",
            duration="3 Days / 2 Nights",
            start_point="Kamalabari Ghat",
            end_point="Garamur Satra",
            min_tourists=2,
            max_tourists=12,
            description="Hands-on bamboo & clay mask making at Samaguri Satra, devotional monk musical performance at Uttar Kamalabari, bicycle village trail, and Mishing stilt cottage stay.",
            activities_included="Mask crafting workshop, Satra monk prayer chanting, Mishing village cycling, sunset boat trail",
            places_covered="Samaguri Satra, Uttar Kamalabari Satra, Auniati Satra, Jengraimukh",
            price_per_person=2100,
            inclusions="Certified cultural guide, workshop materials, traditional welcome lunch",
            exclusions="Island bicycle rentals, ferry tickets across Brahmaputra",
            cancellation_policy="Refundable up to 48 hours prior to start.",
            activity_type="Cultural & Monastic Immersion",
            image_url="/static/images/bihu_dance.jpg",
            status="approved",
            official_license_number="ASM-GUIDE-2024-MAJ-004",
            rating=4.9,
            reviews_count=64
        )
        db.add(pkg_2)

        dist_kmr_metro = district_map.get("kamrup-metro")
        pkg_3 = GuidePackage(
            guide_id=g_profile.id,
            district_id=dist_kmr_metro.id if dist_kmr_metro else 1,
            package_name="Mighty Brahmaputra Sunset Cruise & River Dolphin Trail",
            destination="Brahmaputra River, Guwahati",
            duration="1 Day (Sunset Special)",
            start_point="Uzanbazar Ghat",
            end_point="Sukreswar Ghat",
            min_tourists=1,
            max_tourists=8,
            description="Private country boat cruise on the sacred Brahmaputra. Spot endangered Gangetic dolphins, enjoy golden hour sunset views behind Umananda Island, and savor fresh Assamese pitha with red tea.",
            activities_included="Gangetic Dolphin spotting, boat sunset sailing, birdwatching, Assam orthodox tea session",
            places_covered="Umananda Peacock Island, Urvashi Island channel, Brahmaputra sandbars",
            price_per_person=1800,
            inclusions="Boat captain & licensed naturalist guide, life jackets, tea and snacks",
            exclusions="Island temple entry queues",
            cancellation_policy="Full refund up to 24 hours in advance.",
            activity_type="River Eco-Cruise",
            image_url="https://commons.wikimedia.org/wiki/Special:FilePath/Silhouette_of_a_fisherman_on_boat_during_sunset_at_Brahmaputra_River%2C_Assam%2C_India.jpg",
            status="approved",
            official_license_number="ASM-GUIDE-2024-KMR-012",
            rating=4.88,
            reviews_count=42
        )
        db.add(pkg_3)

        # Seed Properties (Second PDF Section 1)
        prop_1 = Property(
            owner_id=u_owner.id,
            district_id=dist_glg.id if dist_glg else 1,
            property_name="Kaziranga Grassland Eco Lodge",
            property_type="eco",
            property_description="Sustainably constructed bamboo stilt cottages set directly on the grassland boundary. Features farm-to-table Assamese cuisine, solar illumination, and resident naturalists.",
            address="National Highway 37, Kohora Range Fringe, Golaghat",
            pin_code="785609",
            gps_coordinates="26.5833 N, 93.3667 E",
            theme="wildlife",
            total_rooms=6,
            room_types="Bamboo Stilt Cottage, Deluxe Eco Suite",
            number_of_beds=12,
            max_guest_capacity=14,
            facilities="Wi-Fi, Free Parking, Organic Dining, Solar Hot Water, Safari Desk, Power Backup",
            price_per_night=3200,
            taxes_charges=250,
            extra_person_charge=600,
            check_in_time="01:00 PM",
            check_out_time="11:00 AM",
            cancellation_policy="Full refund if cancelled 48 hours before check-in.",
            front_image_url="/static/images/homestay_kaziranga.jpg",
            registration_number="ASM-TOUR-2024-GLG-0001",
            status="approved",
            rating=4.92,
            reviews_count=78
        )
        db.add(prop_1)

        prop_2 = Property(
            owner_id=u_owner.id,
            district_id=dist_majuli.id if dist_majuli else 1,
            property_name="Majuli Riverbreeze Cultural Stilt Homestay",
            property_type="homestay",
            property_description="Traditional Assamese Chang Ghar bamboo stilt architecture with an indigenous host family. Savor freshly brewed Apong, local fish in banana leaf, and evening Satra devotional flute melodies.",
            address="Kamalabari Satra Road, Majuli",
            pin_code="785104",
            gps_coordinates="26.9667 N, 94.1667 E",
            theme="culture",
            total_rooms=4,
            room_types="Traditional Bamboo Stilt Room, Family Quad",
            number_of_beds=8,
            max_guest_capacity=10,
            facilities="Wi-Fi, Home-cooked Ethnic Meals, Bicycle Hire, Cultural Evenings, Hot Water",
            price_per_night=2200,
            taxes_charges=0,
            extra_person_charge=400,
            check_in_time="12:00 PM",
            check_out_time="10:30 AM",
            cancellation_policy="Free cancellation up to 24 hours before check-in.",
            front_image_url="/static/images/homestay_bamboo.jpg",
            registration_number="ASM-TOUR-2024-MAJ-0002",
            status="approved",
            rating=4.85,
            reviews_count=52
        )
        db.add(prop_2)

        dist_jorhat = district_map.get("jorhat")
        prop_3 = Property(
            owner_id=u_owner.id,
            district_id=dist_jorhat.id if dist_jorhat else 1,
            property_name="Borbheta Colonial Heritage Tea Planter Bungalow",
            property_type="tea_bungalow",
            property_description="Century-old colonial heritage tea planter bungalow nestled amidst verdant rolling tea gardens. High ceilings, wide wooden verandahs, English high-tea and estate tastings.",
            address="Borbheta Estate Road, Cinnamara, Jorhat",
            pin_code="785008",
            gps_coordinates="26.7333 N, 94.2167 E",
            theme="tea",
            total_rooms=5,
            room_types="Planter Suite, Colonial Heritage Room",
            number_of_beds=10,
            max_guest_capacity=12,
            facilities="Wi-Fi, Estate Tea Tasting, Fireplace, English Breakfast, Garden Dining, Power Backup",
            price_per_night=4500,
            taxes_charges=400,
            extra_person_charge=800,
            check_in_time="02:00 PM",
            check_out_time="11:30 AM",
            cancellation_policy="Free cancellation up to 48 hours before check-in.",
            front_image_url="/static/images/homestay_tea.jpg",
            registration_number="ASM-TOUR-2024-JOR-0003",
            status="approved",
            rating=4.95,
            reviews_count=64
        )
        db.add(prop_3)

        dist_kmr_m = district_map.get("kamrup-metro")
        prop_4 = Property(
            owner_id=u_owner.id,
            district_id=dist_kmr_m.id if dist_kmr_m else 1,
            property_name="Brahmaputra Sunset Riverside Eco Cottage",
            property_type="homestay",
            property_description="Peaceful riverfront wooden terrace cottage on the banks of the mighty Brahmaputra River. Mesmerizing sunset views, country boat rides, fresh river catch, and serene waterside ambience.",
            address="Uzan Bazar Riverside, MG Road, Guwahati",
            pin_code="781001",
            gps_coordinates="26.1900 N, 91.7500 E",
            theme="river",
            total_rooms=4,
            room_types="Riverside Balcony Room, Sunset Deluxe Suite",
            number_of_beds=8,
            max_guest_capacity=8,
            facilities="Wi-Fi, Riverview Deck, Traditional Assamese Thali, Sunset Boat Desk, Free Parking",
            price_per_night=2800,
            taxes_charges=200,
            extra_person_charge=500,
            check_in_time="01:00 PM",
            check_out_time="11:00 AM",
            cancellation_policy="Full refund up to 24 hours prior to check-in.",
            front_image_url="/static/images/homestay_river.jpg",
            registration_number="ASM-TOUR-2024-KMR-0004",
            status="approved",
            rating=4.9,
            reviews_count=43
        )
        db.add(prop_4)

        dist_dha = district_map.get("dima-hasao")
        prop_5 = Property(
            owner_id=u_owner.id,
            district_id=dist_dha.id if dist_dha else 1,
            property_name="Haflong Misty Peak Mountain Homestay",
            property_type="cottage",
            property_description="Charming hilltop wooden cottage in Assam's only hill station. Panoramic views of mist-clad blue mountains, stone fireplace, orchids, and warm Dimasa tribal hospitality.",
            address="Upper Haflong Ridge Road, Dima Hasao",
            pin_code="788819",
            gps_coordinates="25.1700 N, 93.0200 E",
            theme="hills",
            total_rooms=3,
            room_types="Misty Ridge Room, Attic Pine Suite",
            number_of_beds=6,
            max_guest_capacity=6,
            facilities="Wi-Fi, Mountain Balcony, Bonfire Pit, Trekking Guide, Home Dining, Solar Water",
            price_per_night=2600,
            taxes_charges=150,
            extra_person_charge=500,
            check_in_time="12:00 PM",
            check_out_time="10:00 AM",
            cancellation_policy="Free cancellation up to 48 hours before check-in.",
            front_image_url="/static/images/homestay_hills.jpg",
            registration_number="ASM-TOUR-2024-DHA-0005",
            status="approved",
            rating=4.88,
            reviews_count=36
        )
        db.add(prop_5)
        db.commit()

        # Seed Sample Bookings (Services Used)
        bk_1 = Booking(
            booking_reference="BK-2024-GLG-001",
            user_id=u_tourist.id,
            booking_type="property",
            service_id=prop_1.id,
            service_title=prop_1.property_name,
            provider_id=u_owner.id,
            provider_name=u_owner.full_name,
            district_id=dist_glg.id if dist_glg else 1,
            start_date="2026-10-01",
            end_date="2026-10-03",
            guests_count=2,
            total_amount=6400,
            status="service_used",
            is_reviewed=True
        )
        db.add(bk_1)

        bk_2 = Booking(
            booking_reference="BK-2024-GLG-002",
            user_id=u_tourist.id,
            booking_type="guide_package",
            service_id=pkg_1.id,
            service_title=pkg_1.package_name,
            provider_id=u_guide.id,
            provider_name=u_guide.full_name,
            district_id=dist_glg.id if dist_glg else 1,
            start_date="2026-10-04",
            end_date="2026-10-05",
            guests_count=2,
            total_amount=4800,
            status="service_used",
            is_reviewed=False
        )
        db.add(bk_2)
        db.commit()

        # Seed Review on bk_1
        rev_1 = Review(
            booking_id=bk_1.id,
            user_id=u_tourist.id,
            service_type="property",
            service_id=prop_1.id,
            rating=5,
            comment="Incredible hospitality and authentic Assamese thali meals. We watched elephants grazing right from our stilt balcony!"
        )
        db.add(rev_1)

        # Seed Sample Grievance on bk_2 (Auto-routed to DTO Golaghat)
        officer_glg = db.query(Officer).filter(Officer.district_id == dist_glg.id).first()
        grv_1 = Grievance(
            grievance_number="GRV-2024-GLG-001",
            booking_id=bk_2.id,
            complainant_id=u_tourist.id,
            provider_id=u_guide.id,
            provider_name=u_guide.full_name,
            district_id=dist_glg.id if dist_glg else 1,
            assigned_dto_id=officer_glg.id if officer_glg else None,
            category="Tariff & Overcharging Dispute",
            description="Guide charged ₹500 extra for jeep parking which was stated as included in the statutory package description.",
            status="resolved",
            dto_investigation_notes="DTO inquiry conducted under Section 8 of Assam Tourism Act 2024. Guide reprimanded and issued instant ₹500 refund to complainant tourist. Matter closed satisfactorily.",
            dto_decision="resolved",
            tourist_notified=True
        )
        db.add(grv_1)
        db.commit()
