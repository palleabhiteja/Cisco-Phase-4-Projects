"""SQLite CRUD demonstration for NetPulse.

This script demonstrates Create, Read, Update, and Delete operations
using SQLAlchemy with SQLite persistence.
"""

import tempfile
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository
from app.services.device import DeviceService
from app.models.device import DeviceCreate
from app.db.database import Base
from app.db import models  # noqa: F401


def main():
    """Run CRUD demonstration."""
    # Create a temporary SQLite database for this demo
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name
    
    print("=" * 70)
    print("NetPulse SQLite CRUD Demonstration")
    print("=" * 70)
    print(f"Using temporary database: {db_path}\n")
    
    # Set up SQLAlchemy engine and session
    engine = create_engine(
        f"sqlite:///{db_path}",
        connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(bind=engine)
    
    SessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine
    )
    
    try:
        # CREATE - Add devices to the database
        print("1. CREATE - Registering new devices")
        print("-" * 70)
        session = SessionLocal()
        try:
            repository = SQLAlchemyDeviceRepository(session)
            service = DeviceService(repository)
            
            devices_to_create = [
                {"device_id": "RTR-101", "name": "Branch Router", "device_type": "router", "ip_address": "192.168.1.1"},
                {"device_id": "SW-102", "name": "Floor Switch", "device_type": "switch", "ip_address": "192.168.1.2"},
                {"device_id": "FW-103", "name": "Firewall", "device_type": "firewall", "ip_address": "192.168.1.3"},
            ]
            
            for device_data in devices_to_create:
                device = service.create_device(DeviceCreate(**device_data, status="online"))
                print(f"  ✓ Created: {device.device_id} - {device.name} ({device.device_type})")
            
            session.commit()
            print()
        finally:
            session.close()
        
        # READ - Retrieve devices from the database
        print("2. READ - Retrieving devices")
        print("-" * 70)
        session = SessionLocal()
        try:
            repository = SQLAlchemyDeviceRepository(session)
            service = DeviceService(repository)
            
            devices = service.list_devices()
            print(f"  Total devices in database: {len(devices)}")
            for device in devices:
                print(f"  - {device.device_id}: {device.name} ({device.status})")
            
            # Get specific device
            specific = service.get_device("SW-102")
            print(f"\n  Specific device lookup (SW-102):")
            print(f"    Name: {specific.name}")
            print(f"    Type: {specific.device_type}")
            print(f"    IP: {specific.ip_address}")
            print()
        finally:
            session.close()
        
        # UPDATE - Change device status
        print("3. UPDATE - Changing device status")
        print("-" * 70)
        session = SessionLocal()
        try:
            repository = SQLAlchemyDeviceRepository(session)
            service = DeviceService(repository)
            
            updated, alert = service.update_device_status("RTR-101", "offline")
            print(f"  ✓ Updated RTR-101 status to: {updated.status}")
            if alert:
                print(f"  ✓ Alert created: {alert.message}")
            
            session.commit()
            print()
        finally:
            session.close()
        
        # Verify update persisted
        print("4. VERIFY - Confirming update persisted")
        print("-" * 70)
        session = SessionLocal()
        try:
            repository = SQLAlchemyDeviceRepository(session)
            service = DeviceService(repository)
            
            device = service.get_device("RTR-101")
            print(f"  RTR-101 current status: {device.status}")
            
            alerts = service.list_alerts()
            print(f"  Total alerts: {len(alerts)}")
            for alert in alerts:
                print(f"  - {alert.message}")
            print()
        finally:
            session.close()
        
        # DELETE - Remove a device
        print("5. DELETE - Removing a device (SW-102)")
        print("-" * 70)
        session = SessionLocal()
        try:
            repository = SQLAlchemyDeviceRepository(session)
            
            # Delete device using raw ORM (not in service layer, as requested)
            from app.db.models import DeviceRow
            device_row = session.query(DeviceRow).filter(DeviceRow.device_id == "SW-102").first()
            if device_row:
                session.delete(device_row)
                session.commit()
                print(f"  ✓ Deleted device SW-102 from database")
            
            print()
        finally:
            session.close()
        
        # Verify delete
        print("6. VERIFY - Confirming delete")
        print("-" * 70)
        session = SessionLocal()
        try:
            repository = SQLAlchemyDeviceRepository(session)
            service = DeviceService(repository)
            
            devices = service.list_devices()
            print(f"  Remaining devices: {len(devices)}")
            for device in devices:
                print(f"  - {device.device_id}: {device.name}")
            print()
        finally:
            session.close()
        
        print("=" * 70)
        print("CRUD Demonstration Complete")
        print("=" * 70)
        print("\nSummary:")
        print("  • CREATE: Registered 3 devices")
        print("  • READ: Retrieved and listed devices")
        print("  • UPDATE: Changed device status (online → offline)")
        print("  • DELETE: Removed device SW-102 from database")
        print("  • VERIFY: Confirmed all operations persisted in SQLite")
        
    finally:
        # Cleanup temporary database
        if os.path.exists(db_path):
            os.unlink(db_path)
            print(f"\n✓ Temporary database cleaned up: {db_path}")


if __name__ == "__main__":
    main()
