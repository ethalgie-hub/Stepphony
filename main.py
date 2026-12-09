#_______________________________________________________________________________________
#               LIBRARIES
#_______________________________________________________________________________________

from colorama import init, Fore as COLOR #CHANGES COLORS OF PRINTED TEXT
import pymupdf
import os
import shutil
import img_to_midi as ImgToMidiAI       #img_to_midi  was completly written by AI models
import music_player as MusicPlayerAI    #music_player was completly written by AI models
import mido



#_______________________________________________________________________________________
#               Function definitions
#_______________________________________________________________________________________

def pdf_to_jpeg(filename):
    # Converts a file from pdf to images and returns the number of pages
    with pymupdf.open(filename) as pdf_file:
        for page in range(pdf_file.page_count):
            cur_page = pdf_file.load_page(page)
            cur_image = cur_page.get_pixmap(dpi=300)
            cur_image.save(f"{DES_path}image_{page}.jpeg") # saves the image to Program folder
            imgList.append(f"{DES_path}image_{page}.jpeg")
            print(COLOR.YELLOW + f"\tPage number {page+1} saved successfuly") 
        return pdf_file.page_count


def resolve_note_overflow(notes, max_notes):
    notes = Music.sort(notes, "note")

    n = len(notes)

    if n <= max_notes:
        return []

    removed_notes = []
    num_notes_to_remove = n - max_notes

    if num_notes_to_remove % 2 == 0: # if num_notes_to_be_removed is even remove Q1 and Q3
        q1 = n // 4
        q3 = n - 1 - q1

        removed_notes.append(notes.pop(q3))
        removed_notes.append(notes.pop(q1))
    else:
        removed_notes.append(notes.pop(n // 2))

    return removed_notes + resolve_note_overflow(notes, max_notes)


    
#_______________________________________________________________________________________
#               INITIALIZATION
init(autoreset=True) # resets the color of printed text after each print

SRC_path = "MusicSheets/"       #Source path 
DES_path = "ProgramRun/"        #Destination - Directory
#TAR_path                       #Target -       Specific file
AUDIVERIS_path = "Dependencies/Audiveris/Audiveris.exe"
MidiPath = f"{DES_path}music.midi"

os.makedirs(DES_path, exist_ok=True) # Creates a folder named ProgramRun and if the folder exists pass

filesInFolder = os.listdir(DES_path)
for file in filesInFolder:
    os.remove(DES_path+file)

class Music:
    def __init__(self, atime, event, note, velocity, track = 1, channel = 0 ):
        self.atime = atime      ### Absolute time # non-relative time to apply event
        self.event = event      ### event         # event to be applied {Note_on = 1, Note_off = 0}
        self.note  = note       ### note          # pitch being played {0, 127} 
        self.velo  = velocity   ### velocity      # how hard the note is struck in range 
        self.track = track      ### track         # which track this note exists in
        self.channel = channel  ### channel       # which channel this note exists in

    def sort(notes, sort_method="atime"):
        return sorted(notes, key=lambda note: getattr(note, sort_method))

NUM_MOTORS = 6

#_______________________________________________________________________________________
#               FILE EXTRACTION AND RECOGNITION

# 1) Obtain the midi file from supported file formats


FileWorksWell = False
while FileWorksWell == False: 

    imgList = []

    filename = input("Please enter file name ").strip()
    extention = ((filename.split("."))[-1]).lower()
    

    try:
        TAR_path = SRC_path+filename

        #check if file opens  
        with open(TAR_path, "rb"):
            pass

        # if its a pdf convert to image
        if extention == "pdf":

            #FileWorksWell = True
            print(COLOR.GREEN + "PDF file found\n")
            print(COLOR.YELLOW + "Converting PDF file to image/s")
            page_count = pdf_to_jpeg(TAR_path)

            if page_count == 1: # only one page was found
                print(COLOR.YELLOW + f"{page_count} page was converted successfuly\n")
            elif page_count > 1: # multiple pages were found
                print(COLOR.YELLOW + f"{page_count} pages were converted successfuly\n")
            else:
                print(COLOR.RED + "An error ocurred when trying to convert pdf")


        # if its an image convert to midi
        if extention in ("png", "jpg", "jpeg") or len(imgList) > 0:
            # convert to midi
            FileWorksWell = True

            if len(imgList) == 0:
                print(COLOR.GREEN + "Image file found")
                shutil.copy2(TAR_path, DES_path+filename)
                imgList.append(DES_path+filename)

            print(COLOR.YELLOW + "Converting image/s to a midi file")

            ImgToMidiAI.image_to_midi(   imgList,                   # Src:  list of images
                                MidiPath,                           # dest: name of file created
                                audiveris_path=AUDIVERIS_path,)     # Path to Audiveris.exe

            print(COLOR.YELLOW + "Image/s converted to a midi file successfuly\n")
            extention = "midi"


        # if its midi then run the program
        if (extention == "midi") or (extention == "mid") or (len(imgList)>0):
            if len(imgList) == 0: #originally a midi file
                FileWorksWell = True
                print(COLOR.GREEN + "MIDI file found")
                shutil.copy2(TAR_path, MidiPath)
            # run the actual program
            break #We have a midi file no need to continue looping
        else: 
            print(COLOR.RED + "Incorrect file name or unsupported file format please run the program again and ensure file is in a supported format")
            print(COLOR.RED + "supported formats include: PNG, JPEG, JPG, MIDI, MID, PDF",)

    except FileNotFoundError:
        print(COLOR.RED + "Error: File not found")
        print(COLOR.RED + "Please try again\n\n")
    except OSError:
        print(COLOR.RED + "Error: Could not open file")
        print(COLOR.RED + "Please try again\n\n")


#_______________________________________________________________________________________
#               CREATE ONE LIST OF NOTES

# Add all notes to a single list

midi = mido.MidiFile(MidiPath)
notes = [] 

for track_number, track in enumerate(midi.tracks):
    abs_time = 0

    for event in track:
        abs_time += event.time
        if event.type in ("note_on", "note_off"):
            event_code = int(event.type == "note_on" and event.velocity > 0)

            node = Music(abs_time, event_code, event.note, event.velocity, track_number, event.channel)
            notes.append(node)

notes= Music.sort(notes)

#_______________________________________________________________________________________
#               REMOVE ERRORS

# active_notes = set()

# for note in notes:
#     if note.event == 1:
#         active_notes.add(note.note)
#     elif note.event == 0:
#         if active_notes.__contains__(note.note):
#             active_notes.remove(note.note)
#         else:
#             notes.remove(note)

#   the following ensures that every note turned on is turned back off eventually
#   it also ensures there are no extra turn-note-off as to optimize memory
Looping =0

while Looping < 2:

    active_notes = {}
    invalid_notes = []

    for note in notes:
        key = (note.track, note.channel, note.note)

        if note.event == 1:
            active_notes[key] = note

        elif note.event == 0:
            if key in active_notes:
                active_notes.pop(key)
            else:
                invalid_notes.append(note)

    # Remaining notes that are on without a matching off.
    for v in active_notes.values():
                invalid_notes.append(v)

    if not invalid_notes:
        Looping += 1
    else:
        Looping = 0
        for note in invalid_notes:
            notes.remove(note)

#_______________________________________________________________________________________
#               Ensure only K notes are aloowed to be played at the same time given k is the number of motors
#_______________________________________________________________________________________

active_notes = {}
fixed_notes = notes

for i, note in enumerate(fixed_notes):
    key = (note.track, note.channel, note.note)

    if note.event == 1:
        active_notes[key] = note
    elif note.event == 0:
        active_notes.pop(key, None)

    if len(active_notes) > NUM_MOTORS:
        remove = resolve_note_overflow(list(active_notes.values()), NUM_MOTORS)

        for removed_note in remove:
            fixed_notes.remove(removed_note)

            removed_key = (
                removed_note.track,
                removed_note.channel,
                removed_note.note
            )
            active_notes.pop(removed_key, None)

#_______________________________________________________________________________________
#               Split into lists for motors
#_______________________________________________________________________________________

motor_notes = [[] for _ in range(NUM_MOTORS)]
active_motors = {}  # Maps each active note's key to its motor
free_motors = list(range(NUM_MOTORS))

for note in Music.sort(fixed_notes):
    key = (note.track, note.channel, note.note)

    if note.event == 1:
        if key not in active_motors:
            if not free_motors:
                raise ValueError("Too many simultaneous notes")

            active_motors[key] = free_motors.pop(0)

        motor = active_motors[key]
        motor_notes[motor].append(note)

    elif note.event == 0:
        if key in active_motors:
            motor = active_motors.pop(key)
            motor_notes[motor].append(note)
            free_motors.append(motor)



#_______________________________________________________________________________________
#               Finalizing

while True:
    selected_mode = input("Mode [0 = sheet music, 1 = MIDI playback, 2 = optimized lists] (default 1): ").strip() or "1"
    if selected_mode in ("0", "1", "2"):
        break
    print("Enter 0, 1, or 2.")

mode = int(selected_mode)

if mode == 2:
    MusicPlayerAI.play_motors(
    motor_notes,
    time_unit="ticks",
    midi_path=MidiPath
)
else:
    score_path = MusicPlayerAI.play(
        MidiPath, mode=mode, instrument="piano"
    )
    if mode == 0:
        print(f"Sheet music saved to {score_path}")