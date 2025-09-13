import pandas as pd
import os
import sys

def debug_file_loading():
    print("🔍 DEBUGGING APPLE ECOSYSTEM FILE LOADING")
    print("=" * 50)
    
    current_dir = os.getcwd()
    print(f"📁 Current working directory: {current_dir}")
    

    data_paths = [
        'data/processed/cleaned_amazon_reviews_dataset.csv',
        'data/processed/cleaned_google_playstore_dataset.csv', 
        'data/processed/cleaned_movielens.csv',
        'data/processed/cleaned_spotify_dataset.csv'
    ]
    
    print(f"\n📂 Looking for files:")
    for path in data_paths:
        print(f"   {path}")
    

    processed_dir = 'data/processed'
    print(f"\n📁 Checking directory: {processed_dir}")
    if os.path.exists(processed_dir):
        print(f"✅ Directory exists!")
        files_in_dir = os.listdir(processed_dir)
        print(f"📄 Files in directory: {files_in_dir}")
    else:
        print(f"❌ Directory does not exist!")
        print("🛠️  Creating directory...")
        os.makedirs(processed_dir, exist_ok=True)
        print("✅ Directory created!")
    

    print(f"\n🔍 INDIVIDUAL FILE CHECK:")
    for i, path in enumerate(data_paths):
        print(f"\n--- File {i+1}: {path} ---")
        
        if os.path.exists(path):
            print(f"✅ File exists!")
            try:

                df = pd.read_csv(path)
                print(f"📊 Shape: {df.shape}")
                print(f"📋 Columns: {list(df.columns)[:5]}...") 
                

                required_cols = ['user_id', 'item_id', 'rating']
                missing_cols = [col for col in required_cols if col not in df.columns]
                
                if missing_cols:
                    print(f"❌ Missing required columns: {missing_cols}")
                    print(f"🔧 Available columns: {list(df.columns)}")
                else:
                    print(f"✅ All required columns present!")
                    
            except Exception as e:
                print(f"❌ Error loading file: {e}")
        else:
            print(f"❌ File does not exist!")
            

            filename = os.path.basename(path)
            if os.path.exists(filename):
                print(f"🔍 Found file in current directory: {filename}")
                print(f"🚚 Need to move to: {path}")
            else:
                print(f"❌ File not found anywhere!")
    

    print(f"\n📄 All CSV files in current directory:")
    csv_files = [f for f in os.listdir('.') if f.endswith('.csv')]
    for csv_file in csv_files:
        print(f"   {csv_file}")

if __name__ == "__main__":
    debug_file_loading()
