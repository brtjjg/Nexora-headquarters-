"""Seed the database with initial data for Nexora Technologies."""

from datetime import date, datetime
from app import create_app
from app.extensions import db
from app.models.user import User
from app.models.office import Office
from app.models.department import Department
from app.models.employee import Employee
from app.models.platform import Platform
from app.models.company import (
    CompanyProfile, CompanyMilestone, CompanyService, CompanySocialLink,
)

app = create_app()

with app.app_context():
    # ═══════════════════════════════════════════════════════════════════
    # 1. CEO USER
    # ═══════════════════════════════════════════════════════════════════
    ceo_user = User.query.filter_by(role="ceo").first()
    if not ceo_user:
        ceo_user = User(
            email="ceo@nexora.tech",
            full_name="Nexora CEO",
            role="ceo",
        )
        ceo_user.set_password("ChangeMe123!")
        db.session.add(ceo_user)
        db.session.commit()
        print(f"✓ CEO user created: {ceo_user.email}")

    # ═══════════════════════════════════════════════════════════════════
    # 2. COMPANY PROFILE
    # ═══════════════════════════════════════════════════════════════════
    if not CompanyProfile.query.first():
        profile = CompanyProfile(
            legal_name="Nexora Technologies",
            display_name="Nexora Technologies",
            tagline="Intelligent, secure and accessible technology — built in Africa",
            hq_city="Nairobi",
            hq_country="Kenya",
            hq_timezone="Africa/Nairobi",
            email_general="hello@nexora.tech",
            website_url="https://nexora.tech",
            vision=(
                "To become a globally recognized technology company, built in Africa, "
                "delivering innovative, reliable and transformative digital solutions."
            ),
            mission=(
                "To design, develop and deliver intelligent, secure and accessible "
                "technology solutions that solve real-world problems, create "
                "opportunities and drive sustainable growth."
            ),
            core_values=[
                {"title": "Innovation", "description": "We build what doesn't exist yet."},
                {"title": "Integrity", "description": "We do what we say, especially when it's hard."},
                {"title": "Excellence", "description": "Good enough isn't."},
                {"title": "Accessibility", "description": "Technology should serve everyone."},
                {"title": "Security", "description": "Trust is earned through protection."},
            ],
            founded_year=2024,
            updated_by=ceo_user.id,
        )
        db.session.add(profile)
        db.session.commit()
        print("✓ Company profile initialized")

    # ═══════════════════════════════════════════════════════════════════
    # 3. OFFICES
    # ═══════════════════════════════════════════════════════════════════
    if not Office.query.first():
        hq_office = Office(
            name="Nairobi Headquarters",
            office_type="headquarters",
            country="Kenya",
            city="Nairobi",
            address="Nairobi, Kenya",
            timezone="Africa/Nairobi",
            opened_date=date(2024, 1, 1),
        )
        db.session.add(hq_office)
        db.session.commit()
        print(f"✓ Office created: {hq_office.name}")

    # ═══════════════════════════════════════════════════════════════════
    # 4. DEPARTMENTS
    # ═══════════════════════════════════════════════════════════════════
    if not Department.query.first():
        depts = [
            Department(name="Executive Office", code="EXEC", display_order=1,
                       description="CEO and executive support"),
            Department(name="Finance", code="FIN", display_order=2,
                       description="CFO, accounting and financial control"),
            Department(name="Human Resources", code="HR", display_order=3,
                       description="People operations and employee experience"),
            Department(name="Technology", code="TECH", display_order=4,
                       description="Engineering, product and infrastructure"),
            Department(name="Cybersecurity", code="SEC", display_order=5,
                       description="Security operations and compliance"),
            Department(name="Operations", code="OPS", display_order=6,
                       description="Business operations and delivery"),
            Department(name="Business Development", code="BD", display_order=7,
                       description="Sales, partnerships and country representation"),
            Department(name="Marketing", code="MKT", display_order=8,
                       description="Brand, growth and communications"),
        ]
        db.session.add_all(depts)
        db.session.commit()
        print(f"✓ {len(depts)} departments created")

    # ═══════════════════════════════════════════════════════════════════
    # 5. PLATFORMS
    # ═══════════════════════════════════════════════════════════════════
    if not Platform.query.first():
        platforms = [
            Platform(name="Nexora Academy", slug="academy", status="active",
                     platform_type="education",
                     description="Education, students, payments, courses and certificates"),
            Platform(name="Nexora CyberShield", slug="cybershield", status="development",
                     platform_type="cybersecurity",
                     description="Security clients, contracts, assessments and monitoring"),
            Platform(name="Nexora Studio", slug="studio", status="development",
                     platform_type="media",
                     description="Video production, projects and production costs"),
            Platform(name="Nexora Market", slug="market", status="active",
                     platform_type="marketplace",
                     description="Products, orders, sales and commissions"),
            Platform(name="Contributor Portal", slug="contributors", status="active",
                     platform_type="portal",
                     description="Contributors, submissions, approvals and earnings"),
            Platform(name="Nexora Certificates", slug="certificates", status="active",
                     platform_type="credentials",
                     description="Certificate issuance and verification"),
            Platform(name="Nexora Financials", slug="financials", status="planned",
                     platform_type="finance",
                     description="Accounting, financial records and reporting"),
        ]
        db.session.add_all(platforms)
        db.session.commit()
        print(f"✓ {len(platforms)} platforms created")

    # ═══════════════════════════════════════════════════════════════════
    # 6. CEO EMPLOYEE RECORD (linking user to employee)
    # ═══════════════════════════════════════════════════════════════════
    if not Employee.query.first():
        exec_dept = Department.query.filter_by(code="EXEC").first()
        hq = Office.query.filter_by(office_type="headquarters").first()

        ceo_employee = Employee(
            employee_number="NEX-2024-0001",
            user_id=ceo_user.id,
            first_name="Nexora",
            last_name="CEO",
            email=ceo_user.email,
            job_title="Chief Executive Officer",
            employment_type="full_time",
            employment_status="active",
            hire_date=date(2024, 1, 1),
            department_id=exec_dept.id if exec_dept else None,
            office_id=hq.id if hq else None,
            approved_by=ceo_user.id,
            approved_at=datetime.utcnow(),
            bio="Founder and CEO of Nexora Technologies.",
        )
        db.session.add(ceo_employee)
        db.session.commit()
        print(f"✓ CEO employee record created: {ceo_employee.employee_number}")

        # Set department head
        if exec_dept:
            exec_dept.head_employee_id = ceo_employee.id
            db.session.commit()

    # ═══════════════════════════════════════════════════════════════════
    # 7. SERVICES
    # ═══════════════════════════════════════════════════════════════════
    if not CompanyService.query.first():
        services = [
            CompanyService(name="Nexora Academy", category="Education",
                           platform_slug="academy", is_featured=True, display_order=1,
                           short_description="Education, students, payments, courses and certificates"),
            CompanyService(name="Nexora CyberShield", category="Cybersecurity",
                           platform_slug="cybershield", is_featured=True, display_order=2,
                           short_description="Security clients, contracts, assessments and monitoring"),
            CompanyService(name="Nexora Studio", category="Media",
                           platform_slug="studio", display_order=3,
                           short_description="Video production, projects and production costs"),
            CompanyService(name="Nexora Market", category="Marketplace",
                           platform_slug="market", display_order=4,
                           short_description="Products, orders, sales and commissions"),
            CompanyService(name="Nexora Certificates", category="Credentials",
                           platform_slug="certificates", display_order=5,
                           short_description="Certificate issuance and verification"),
            CompanyService(name="Nexora Financials", category="Finance",
                           platform_slug="financials", display_order=6,
                           short_description="Accounting, financial records and reporting"),
        ]
        db.session.add_all(services)
        db.session.commit()
        print(f"✓ {len(services)} services created")

    # ═══════════════════════════════════════════════════════════════════
    # 8. MILESTONES
    # ═══════════════════════════════════════════════════════════════════
    if not CompanyMilestone.query.first():
        db.session.add(CompanyMilestone(
            title="Nexora Technologies founded",
            description="Company established with a vision to build world-class technology from Africa.",
            milestone_date=date(2024, 1, 1),
            category="founding",
        ))
        db.session.commit()
        print("✓ Milestones seeded")

    print("\n" + "=" * 60)
    print("✅ Seed complete")
    print("=" * 60)
    print(f"   Login:    {ceo_user.email}")
    print(f"   Password: ChangeMe123!  ⚠ CHANGE IMMEDIATELY")
    print()
