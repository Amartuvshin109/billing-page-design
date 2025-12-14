#!/usr/bin/env python3
"""
🔄 Asterisk Billing v2.0 - Google OAuth Migration Tool
Автомат migration ажиллуулагч script
"""
import pymysql
import os

# ANSI color codes
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
MAGENTA = '\033[95m'
CYAN = '\033[96m'
RESET = '\033[0m'
BOLD = '\033[1m'

# Database configuration
DB_HOST = 'localhost'
DB_PORT = 3306
DB_USER = 'root'
DB_PASSWORD = '1234'  # ⚠️ Энийг өөрчил
DB_NAME = 'billing_db'


def print_header():
    """Header харуулах"""
    print("\n" + "="*70)
    print(f"{CYAN}{BOLD}🔄 ASTERISK BILLING v2.0 - GOOGLE OAUTH MIGRATION{RESET}")
    print("="*70)


def print_section(title):
    """Section header"""
    print(f"\n{BLUE}{BOLD}{'='*70}{RESET}")
    print(f"{BLUE}{BOLD}{title}{RESET}")
    print(f"{BLUE}{BOLD}{'='*70}{RESET}")


def print_success(message):
    """Success мессеж"""
    print(f"{GREEN}✅ {message}{RESET}")


def print_error(message):
    """Error мессеж"""
    print(f"{RED}❌ {message}{RESET}")


def print_warning(message):
    """Warning мессеж"""
    print(f"{YELLOW}⚠️  {message}{RESET}")


def print_info(message):
    """Info мессеж"""
    print(f"{CYAN}ℹ️  {message}{RESET}")


def check_connection():
    """Database холболт шалгах"""
    print_section("АЛХАМ 1: Database холболт шалгах")
    
    try:
        connection = pymysql.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME
        )
        
        print_info(f"Host: {DB_HOST}:{DB_PORT}")
        print_info(f"User: {DB_USER}")
        print_info(f"Database: {DB_NAME}")
        
        cursor = connection.cursor()
        cursor.execute("SELECT VERSION()")
        version = cursor.fetchone()[0]
        
        connection.close()
        
        print_success(f"MySQL холболт амжилттай! (Version: {version})")
        return True
        
    except Exception as e:
        print_error(f"Холболт амжилтгүй: {e}")
        print_warning(f"config.py эсвэл database_setup.py дотор DB_PASSWORD шалгаарай!")
        return False


def check_existing_columns():
    """Баганууд байгаа эсэхийг шалгах"""
    print_section("АЛХАМ 2: Одоогийн schema шалгах")
    
    try:
        connection = pymysql.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME
        )
        
        cursor = connection.cursor()
        cursor.execute("""
            SELECT COLUMN_NAME
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_SCHEMA = %s
              AND TABLE_NAME = 'users'
              AND COLUMN_NAME IN ('oauth_provider', 'oauth_id', 'avatar_url')
        """, (DB_NAME,))
        
        existing_columns = [row[0] for row in cursor.fetchall()]
        
        if len(existing_columns) == 3:
            print_warning("OAuth баганууд аль хэдийн байна!")
            print_info("oauth_provider: Байна")
            print_info("oauth_id: Байна")
            print_info("avatar_url: Байна")
            connection.close()
            return True
        elif len(existing_columns) > 0:
            print_warning(f"{len(existing_columns)}/3 багана байна:")
            for col in existing_columns:
                print_info(f"{col}: Байна")
            connection.close()
            return False
        else:
            print_info("OAuth баганууд байхгүй байна")
            print_info("Шинэ баганууд нэмэх шаардлагатай")
            connection.close()
            return False
            
    except Exception as e:
        print_error(f"Шалгалт амжилтгүй: {e}")
        return False


def run_migration():
    """Migration ажиллуулах"""
    print_section("АЛХАМ 3: Migration ажиллуулах")
    
    migration_file = 'migrations/add_oauth_fields.sql'
    
    if not os.path.exists(migration_file):
        print_error(f"{migration_file} файл олдсонгүй!")
        return False
    
    try:
        connection = pymysql.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME,
            autocommit=True
        )
        
        cursor = connection.cursor()
        
        print_info(f"📄 {migration_file} уншиж байна...")
        
        with open(migration_file, 'r', encoding='utf-8') as f:
            sql_content = f.read()
        
        # Execute migration
        for statement in sql_content.split(';'):
            statement = statement.strip()
            if statement and not statement.startswith('--'):
                try:
                    cursor.execute(statement)
                    print_success(f"Query ажиллаж байна...")
                except Exception as e:
                    if "Duplicate" not in str(e):
                        print_warning(f"Query алгассан: {str(e)[:50]}...")
        
        connection.close()
        
        print_success("Migration амжилттай дууслаа!")
        return True
        
    except Exception as e:
        print_error(f"Migration амжилтгүй: {e}")
        return False


def verify_migration():
    """Migration амжилттай эсэхийг шалгах"""
    print_section("АЛХАМ 4: Эцсийн шалгалт")
    
    try:
        connection = pymysql.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME
        )
        
        cursor = connection.cursor()
        cursor.execute("""
            SELECT 
                COLUMN_NAME,
                COLUMN_TYPE,
                IS_NULLABLE
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_SCHEMA = %s
              AND TABLE_NAME = 'users'
              AND COLUMN_NAME IN ('oauth_provider', 'oauth_id', 'avatar_url')
            ORDER BY ORDINAL_POSITION
        """, (DB_NAME,))
        
        columns = cursor.fetchall()
        
        if len(columns) == 3:
            print_success("✅ Бүх OAuth баганууд амжилттай нэмэгдлээ!")
            print()
            for col in columns:
                print(f"  {GREEN}•{RESET} {BOLD}{col[0]:<20}{RESET} {col[1]:<15} {YELLOW}({col[2]}){RESET}")
            
            connection.close()
            return True
        else:
            print_error(f"Зөвхөн {len(columns)}/3 багана нэмэгдсэн!")
            connection.close()
            return False
            
    except Exception as e:
        print_error(f"Шалгалт амжилтгүй: {e}")
        return False


def print_next_steps():
    """Дараагийн алхмууд харуулах"""
    print_section("🎯 ДАРААГИЙН АЛХМУУД")
    
    print(f"\n{CYAN}1. .env файл үүсгэх:{RESET}")
    print(f"   {BOLD}cp .env.example .env{RESET}")
    
    print(f"\n{CYAN}2. .env файл засах:{RESET}")
    print(f"   {YELLOW}SECRET_KEY=your_random_32_char_key{RESET}")
    print(f"   {YELLOW}GOOGLE_CLIENT_ID=xxx.apps.googleusercontent.com{RESET}")
    print(f"   {YELLOW}GOOGLE_CLIENT_SECRET=xxx{RESET}")
    
    print(f"\n{CYAN}3. Google Cloud Console тохируулах:{RESET}")
    print(f"   {BLUE}https://console.cloud.google.com{RESET}")
    print(f"   → Credentials → OAuth 2.0 Client ID үүсгэх")
    print(f"   → Redirect URIs нэмэх:")
    print(f"      {GREEN}http://localhost:5000/oauth/callback{RESET}")
    print(f"      {GREEN}http://127.0.0.1:5000/oauth/callback{RESET}")
    
    print(f"\n{CYAN}4. Dependencies шинэчлэх:{RESET}")
    print(f"   {BOLD}pip install -r requirements.txt{RESET}")
    
    print(f"\n{CYAN}5. Flask сервер эхлүүлэх:{RESET}")
    print(f"   {BOLD}python app.py{RESET}")
    
    print(f"\n{CYAN}6. Browser нээх:{RESET}")
    print(f"   {BLUE}http://localhost:5000{RESET}")
    
    print(f"\n{GREEN}{'='*70}{RESET}")
    print(f"{GREEN}{BOLD}✅ MIGRATION АМЖИЛТТАЙ ДУУСЛАА!{RESET}")
    print(f"{GREEN}{'='*70}{RESET}\n")


def main():
    """Main function"""
    print_header()
    
    # Алхам 1: Холболт шалгах
    if not check_connection():
        print_error("\nХолболт амжилтгүй! Дахин оролдоно уу.")
        return
    
    # Алхам 2: Одоогийн schema шалгах
    already_exists = check_existing_columns()
    
    if already_exists:
        print_warning("\nMigration аль хэдийн ажилласан байна!")
        choice = input(f"\n{YELLOW}Дахин ажиллуулах уу? (y/n): {RESET}").lower()
        if choice != 'y':
            print_info("Цуцлагдлаа.")
            return
    
    # Алхам 3: Migration ажиллуулах
    if not run_migration():
        print_error("\nMigration амжилтгүй!")
        return
    
    # Алхам 4: Шалгах
    if not verify_migration():
        print_error("\nШалгалт амжилтгүй!")
        return
    
    # Дараагийн алхмууд
    print_next_steps()
    
    print(f"{MAGENTA}📚 Дэлгэрэнгүй заавар: MIGRATION_GUIDE.md{RESET}\n")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{YELLOW}⚠️  Цуцлагдлаа.{RESET}\n")
    except Exception as e:
        print(f"\n{RED}❌ Алдаа: {e}{RESET}\n")
