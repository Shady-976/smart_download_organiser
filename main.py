from pathlib import Path
import shutil
import datetime
import json
project_folder=Path(__file__).parent
print(project_folder)
test_folder=project_folder/"test_downloads"
image_folder=test_folder/"Images"
document_folder=test_folder/"documents"
vid_folder=test_folder/"videos"
other_folder=test_folder/"others"
try:
    image_folder.mkdir(exist_ok=True)
    document_folder.mkdir(exist_ok=True)
    vid_folder.mkdir(exist_ok=True)
    other_folder.mkdir(exist_ok=True)

except OSError as e:
    print("Folder creation failed:", e)
settings_path=project_folder/"settings.json"
default_extensions = {
    "images": [".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".tiff", ".ico"],
    "documents": [".pdf", ".docx", ".doc", ".txt", ".xlsx", ".csv", ".pptx"],
    "videos": [".mp4", ".mkv", ".mov", ".avi", ".wmv", ".webm", ".m4v", ".mpeg", ".mpg"]
}
#loading json file of extensions
extensions = {category: ex_list.copy() for category, ex_list in default_extensions.items()}
try:
    with open(settings_path, "r") as file:
        extensions = json.load(file)
except (FileNotFoundError, json.JSONDecodeError):
    extensions = {category: ex_list.copy() for category, ex_list in default_extensions.items()}
except OSError as e:
    print("File access error:", e)
#saving json file of extensions
def save_ex():
   try:
      with open(settings_path,"w")as file:
         json.dump(extensions,file,indent=4)
   except OSError as e:
      print(e)
#loading history 
log_path=project_folder/"move_history.json"
move_history=[]
try:
   with open(log_path,"r") as file:
     move_history=json.load(file)
except (FileNotFoundError,json.JSONDecodeError):
   move_history=[]
except OSError as e:
    print("File access error:", e)
#saving history
def save_history():
   try:
      with open(log_path,"w")as file:
         json.dump(move_history,file,indent=4)
      return True
   except OSError as e:
      print(e)
      return False
#undo function
def undo():
   if not move_history:
      print("nothing to undo")
      return
   last_move=move_history[-1]
   original=Path(last_move["original"])
   destination=Path(last_move["destination"])
   if not destination.exists():
      print("moved file not found")
      return
   if original.exists():
      print("original locationm already exists")
      return
   try:
      shutil.move(destination,original)
      move_history.pop()
      if save_history():
         print("undo succesful")
      else:
         print("file restored but history could not be saved")
   except OSError as e:
      print(e)
#duplicate file handler function
def get_destination(folder,item):
   destination=folder/item.name
   counter=0
   while destination.exists():
      counter+=1
      new_name=f"{item.stem}_{counter}{item.suffix}"
      destination=folder/new_name

   return destination

#dry run user input
user_choice=input("do you want to dry run before moving(yes/no)").strip().lower()
while True:
   if user_choice=="yes":
      dry_run=True
      break
   elif user_choice=="no":
      dry_run=False
      break
   else:
      print("invalid choice")
      user_choice=input("do you want to dry run before moving(yes/no)").strip().lower()
#sorting loop
try:
    items = list(test_folder.iterdir())
except OSError as e:
    print("Could not access test_downloads folder:", e)
    items = []

for item in items:
    if item.is_file():
      extension=item.suffix.lower()
      if extension in extensions["images"]:
        destination=get_destination(image_folder,item)
        if dry_run:
              print("would move",item.name,"->",destination)
        else:
           try:
              shutil.move(item,destination)
              record = {
                       "original": str(item),
                       "destination": str(destination)
                       }
              move_history.append(record)
              save_history()
           except OSError as e:
              print(e)

      elif extension in extensions["documents"]:
        destination=get_destination(document_folder,item)
        if dry_run:
              print("would move",item.name,"->",destination)
        else:
           try:
              shutil.move(item,destination)
              record={
                  "original": str(item),
                  "destination": str(destination)
                  }
              move_history.append(record)
              save_history()
           except OSError as e:
              print(e)  

      elif extension in extensions["videos"]: 
        destination=get_destination(vid_folder,item)
        if dry_run:
              print("would move",item.name,"->",destination)
        else:
           try:
               shutil.move(item,destination)
               record={
                     "original": str(item),
                     "destination": str(destination)
                      }
               move_history.append(record)
               save_history()
           except OSError as e:
              print(e)

      else:
         new_ex=extension
         print(f"unknown extension found{new_ex}")
         print("1.images")
         print("2.documents")
         print("3.videos")
         user_choice=input("which folder do u want this file go to?")
         if user_choice=="1":
            catogory="images"
            destination_folder=image_folder
         elif user_choice=="2":
            catogory="documents"
            destination_folder=document_folder
         elif user_choice=="3":
            catogory="videos"
            destination_folder=vid_folder
         else:
            print("invalid choice moving the file to others")
            catogory="others"
            destination_folder=other_folder
         if user_choice in ["1", "2", "3"]:
            if new_ex not in extensions[catogory]:
              extensions[catogory].append(new_ex)
            save_ex()
         destination=get_destination(destination_folder,item)
         if dry_run:
              print("would move",item.name,"->",destination)
         else:
           try:
              shutil.move(item,destination)
              record={
                  "original": str(item),
                  "destination": str(destination)
                  }
              move_history.append(record)
              save_history()
           except OSError as e:
              print(e)
#undo input
choice=input("would you like to undo the movement of file:(yes/no)").strip().lower()
while True:
   if choice=="yes":
      undo()
      break
   elif choice=="no":
      break
   else:
      print("invalid choice")
      choice=input("would you like to undo the movement of file:(yes/no)").strip().lower()
#movement history input
history_choice=input("would you like to see movement history:(yes/no)").strip().lower()
while True:
   if history_choice=="yes":
      print(move_history)
      break
   elif history_choice=="no":
      break
   else:
      print("invalid choice")
      history_choice=input("would you like to see movement history:(yes/no)").strip().lower()

folders = [image_folder, document_folder, vid_folder, other_folder]
#large file detection
def large_file(folder):
   large_count=0
   try:
      for item in folder.iterdir():
         if item.is_file():
            try:
               size_bytes=item.stat().st_size
            except OSError as e:
               print(e)
               continue
            size_mb=size_bytes/(1024*1024)
            if size_mb>=100:
               print(item.name,"is a large file")
               large_count+=1
   except OSError as e:
      print(e)
   return large_count
#Number of large files in all folders
total_large=0
for i in folders:
   large_counter=large_file(i)
   total_large+=large_counter
#old file detection
def old_file(folder):
   current_time=datetime.datetime.now()
   counter_old=0
   try:
      for item in folder.iterdir():
         if item.is_file():
            try:
               modified_time=datetime.datetime.fromtimestamp(item.stat().st_mtime)
            except OSError as e:
               print(e)
               continue
            difference=current_time-modified_time
            days_old=difference.days
            if days_old>30:
             print(item.name,"is an old file")
             counter_old+=1
   except OSError as e:
      print(e)
   return counter_old
#number of old files in all folders
total_old=0
for i in folders:
   old_count=old_file(i)
   total_old+=old_count
print("===ORGANISE SUMMARY===")
print("total large files:",total_large)
print("total old files:",total_old)
def categorise(folder):
   small=0
   med=0
   try:
      for item in folder.iterdir():
         if item.is_file():
            try:
                size_bytes=item.stat().st_size
            except OSError as e:
               print(e)
               continue
            size_mb=size_bytes/(1024*1024)
            if size_mb>10 and size_mb<100:
               print(item.name,"is an medium file")
               med+=1
            elif size_mb<=10:
               print(item.name,"is an small file")
               small+=1
   except OSError as e:
      print(e)
   return med,small
small_total=0
med_total=0
for i in folders:
   m,s=categorise(i)
   small_total+=s
   med_total+=m
print("total number of small files:",small_total)
print("total number of medium files:",med_total)

   