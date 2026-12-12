#!/usr/bin/env python3
import json,os
from datetime import datetime
def show_json_file(file_path,title):
    if not os.path.exists(file_path):print(f"❌ {title}: File not found at {file_path}");return
    print(f"\n📊 === {title} ===")
    try:
        with open(file_path,'r',encoding='utf-8') as f:data=json.load(f)
        if isinstance(data,dict):
            print(f"📋 Total entries: {len(data)}")
            if data:
                print("\n📄 Contents:")
                for i,(key,value) in enumerate(data.items(),1):
                    print(f"\n--- Entry {i}: {key} ---")
                    if isinstance(value,dict):
                        for field,val in value.items():
                            if field=='password_hash':print(f"  {field}: [HIDDEN - {len(str(val))} chars]")
                            else:print(f"  {field}: {val}")
                    else:print(f"  Value: {value}")
            else:print("📭 No data found")
        elif isinstance(data,list):
            print(f"📋 Total items: {len(data)}")
            for i,item in enumerate(data,1):
                print(f"\n--- Item {i} ---")
                if isinstance(item,dict):
                    for field,val in item.items():
                        if field=='password_hash':print(f"  {field}: [HIDDEN - {len(str(val))} chars]")
                        else:print(f"  {field}: {val}")
                else:print(f"  {item}")
    except json.JSONDecodeError as e:print(f"❌ Error reading JSON: {e}")
    except Exception as e:print(f"❌ Error: {e}")
def main():
    print("🐍 Python Storage Data Viewer");print("="*50)
    data_dir="data"
    if not os.path.exists(data_dir):print(f"❌ Data directory not found: {data_dir}");return
    users_file=os.path.join(data_dir,"users.json");show_json_file(users_file,"USERS STORAGE")
    documents_file=os.path.join(data_dir,"documents.json");show_json_file(documents_file,"DOCUMENTS STORAGE")
    print(f"\n📁 === DATA DIRECTORY CONTENTS ===");print(f"Directory: {os.path.abspath(data_dir)}")
    files=os.listdir(data_dir)
    if files:
        for file in files:
            file_path=os.path.join(data_dir,file)
            size=os.path.getsize(file_path)
            modified=datetime.fromtimestamp(os.path.getmtime(file_path))
            print(f"  📄 {file} ({size} bytes) - Modified: {modified}")
    else:print("📭 No files in data directory")
if __name__=="__main__":main()
