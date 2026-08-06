"""
Orion AI - Database Seeder
Populates database with sample data for testing.
"""
import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import select
from app.core.database import AsyncSessionLocal, engine, Base
from app.models.models import User, Document, Lead, Conversation, Message, LeadStatus
from app.services.auth_service import AuthService


async def seed_database():
    """Seed the database with sample data."""
    print("🌱 Seeding database...")
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async with AsyncSessionLocal() as session:
        # Create admin user
        existing = await session.execute(select(User).where(User.email == "admin@orion.com"))
        if not existing.scalar_one_or_none():
            admin = User(
                email="admin@orion.com",
                hashed_password=AuthService.hash_password("admin123"),
                full_name="Admin User",
                role="admin"
            )
            session.add(admin)
            print("✅ Created admin user (admin@orion.com / admin123)")
        
        # Create sample leads
        sample_leads = [
            {
                "name": "Rajesh Kumar",
                "email": "rajesh@miningcorp.com",
                "phone": "+91 9876543210",
                "company": "Mining Corp India",
                "industry": "Mining",
                "country": "India",
                "application": "Dragline ropes for open cast mining",
                "requirement": "Need heavy-duty wire ropes for dragline operations",
                "quantity": "500 meters",
                "timeline": "Within 2 weeks",
                "status": LeadStatus.NEW.value,
                "score": 85,
            },
            {
                "name": "Sarah Johnson",
                "email": "sarah@construction.co.uk",
                "phone": "+44 2071234567",
                "company": "London Construction Ltd",
                "industry": "Construction",
                "country": "United Kingdom",
                "application": "Tower crane wire ropes",
                "requirement": "Replacement ropes for 3 tower cranes",
                "quantity": "1200 meters",
                "timeline": "1 month",
                "status": LeadStatus.QUALIFIED.value,
                "score": 90,
            },
            {
                "name": "Ahmed Al-Farsi",
                "email": "ahmed@gulfmarine.ae",
                "phone": "+971 501234567",
                "company": "Gulf Marine Services",
                "industry": "Marine",
                "country": "UAE",
                "application": "Mooring ropes for offshore platform",
                "requirement": "Corrosion-resistant marine grade ropes",
                "quantity": "800 meters",
                "timeline": "3 weeks",
                "status": LeadStatus.CONTACTED.value,
                "score": 75,
            },
        ]
        
        for lead_data in sample_leads:
            existing_lead = await session.execute(
                select(Lead).where(Lead.email == lead_data["email"])
            )
            if not existing_lead.scalar_one_or_none():
                lead = Lead(**lead_data)
                session.add(lead)
        
        print(f"✅ Added {len(sample_leads)} sample leads")
        
        # Create sample conversations with messages
        sample_conversations = [
            {
                "session_id": "sample-conv-001",
                "channel": "website",
                "title": "Mining rope inquiry",
                "messages": [
                    {"role": "user", "content": "I need wire ropes for mining operations"},
                    {"role": "assistant", "content": "I'd be happy to help you find the right wire ropes for mining operations. Could you tell me more about your specific application? For example:\n\n• What type of mining equipment will use the ropes?\n• What is the required diameter?\n• What load capacity do you need?\n• What length of rope do you require?"},
                    {"role": "user", "content": "We need ropes for a dragline, about 32mm diameter, 500 meters"},
                    {"role": "assistant", "content": "For dragline operations with 32mm diameter, I recommend our **6x36 IWRC (Independent Wire Rope Core)** construction. This is ideal for mining applications due to:\n\n• High breaking strength\n• Excellent abrasion resistance\n• Superior fatigue life\n• Resistance to crushing on drum\n\nWould you like me to prepare a detailed quotation for 500 meters?"},
                ]
            },
        ]
        
        for conv_data in sample_conversations:
            existing_conv = await session.execute(
                select(Conversation).where(Conversation.session_id == conv_data["session_id"])
            )
            if not existing_conv.scalar_one_or_none():
                conversation = Conversation(
                    session_id=conv_data["session_id"],
                    channel=conv_data["channel"],
                    title=conv_data["title"]
                )
                session.add(conversation)
                await session.flush()
                
                for msg_data in conv_data["messages"]:
                    message = Message(
                        conversation_id=conversation.id,
                        role=msg_data["role"],
                        content=msg_data["content"]
                    )
                    session.add(message)
        
        print(f"✅ Added {len(sample_conversations)} sample conversations")
        
        await session.commit()
    
    print("🎉 Database seeding complete!")
    print("\n📝 Default credentials:")
    print("   Email: admin@orion.com")
    print("   Password: admin123")


if __name__ == "__main__":
    asyncio.run(seed_database())
