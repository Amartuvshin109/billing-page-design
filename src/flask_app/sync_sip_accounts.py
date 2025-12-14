#!/usr/bin/env python
"""
Sync SIP Accounts - Database-аас Asterisk sip.conf руу sync хийх
================================================================================
Database-д байгаа бүх хэрэглэгчдэд SIP account үүсгэнэ

Usage:
    python sync_sip_accounts.py
"""

import os
import sys
from app import app, db
from models import User
from asterisk_integration import AsteriskIntegration

def sync_all_sip_accounts():
    """Database-аас бүх хэрэглэгчдийг уншиж Asterisk SIP account үүсгэх"""
    
    with app.app_context():
        # Бүх хэрэглэгчдийг татах
        users = User.query.all()
        
        print("=" * 80)
        print(f"🔄 SIP Accounts sync хийж байна...")
        print(f"📊 Нийт хэрэглэгчид: {len(users)}")
        print("=" * 80)
        
        # Asterisk integration үүсгэх (FILE MODE)
        asterisk = AsteriskIntegration(mode='file', sip_type='legacy', db=db)
        
        success_count = 0
        failed_count = 0
        skipped_count = 0
        
        for user in users:
            phone = user.phone
            name = user.name
            account_type = user.type
            
            print(f"\n📞 Processing: {phone} ({name}) - {account_type}")
            
            # Check if SIP peer already exists in sip.conf
            sip_conf_path = "/etc/asterisk/sip.conf"
            
            try:
                with open(sip_conf_path, 'r') as f:
                    content = f.read()
                    
                if f"[{phone}]" in content:
                    print(f"   ⏭️  SKIP: SIP peer '{phone}' хэдийн байна")
                    skipped_count += 1
                    continue
            except FileNotFoundError:
                print(f"   ⚠️  WARNING: {sip_conf_path} олдсонгүй")
            except PermissionError:
                print(f"   ⚠️  WARNING: {sip_conf_path} уншихад permission алдаа")
            
            # Create SIP account
            try:
                result = asterisk.create_sip_account(
                    username=phone,
                    password="",  # No password for legacy SIP
                    display_name=name,
                    extension=phone,
                    account_type=account_type
                )
                
                if result['success']:
                    print(f"   ✅ SUCCESS: {result['message']}")
                    success_count += 1
                else:
                    print(f"   ❌ FAILED: {result['message']}")
                    failed_count += 1
                    
            except Exception as e:
                print(f"   ❌ ERROR: {str(e)}")
                failed_count += 1
        
        # Summary
        print("\n" + "=" * 80)
        print("📊 SYNC SUMMARY:")
        print("=" * 80)
        print(f"✅ Success:  {success_count}")
        print(f"❌ Failed:   {failed_count}")
        print(f"⏭️  Skipped:  {skipped_count}")
        print(f"📊 Total:    {len(users)}")
        print("=" * 80)
        
        if success_count > 0:
            print("\n🔄 Asterisk reload хийж байна...")
            asterisk._reload_asterisk()
            print("✅ Reload бүрэн дууслаа!")
        
        print("\n🎉 Sync бүрэн дууслаа!")
        print("\n📋 Verification:")
        print("   sudo asterisk -rx 'sip show peers'")
        print("   sudo tail -50 /etc/asterisk/sip.conf")
        print("=" * 80)

if __name__ == '__main__':
    sync_all_sip_accounts()
