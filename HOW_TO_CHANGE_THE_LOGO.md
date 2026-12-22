# How to change the logo yourself

All the logo's colours, and how strong the cheek blush is, are set in one small file: `scripts/palette.py`. To change one, you edit a value there and run one command. That rebuilds the logos in `dist/`, the preview page and the whole `Vernon_Logo_Pack` folder, including the colour notes on its cover page.

Nothing goes to GitHub until you push, so it is safe to try things.

## Example: change the cheek blush to 14%

1. **Open the settings file.** In the project folder, open the `scripts` folder, right-click `palette.py` and choose **Open with → Notepad**. Don't double-click it: that would run it instead of opening it.

2. **Change the value.** Find this line (shown here at 28%):

   ```
   BLUSH_OPACITY = .28   # how strong the cheeks are in the centre, from 0 (gone) to 1 (solid)
   ```

   Change `.28` to `.14` and save with Ctrl+S. The value is a share of 1: `.14` is 14%, `.2` is 20%, and `0` removes the blush. Change only the value. The text after `#` is just a note.

3. **Rebuild.** In the project folder, right-click an empty space and choose **Open in Terminal**. Type this and press Enter:

   ```powershell
   .\.venv\Scripts\python scripts\trace.py
   ```

   It takes about half a minute. It's done when it has listed the 10 files of the logo pack.

4. **Check it.** Open `Vernon_Logo_Pack\00_Open_Me_First_Preview.pdf`: under Chili red it now says *Cheeks: #D0290F, 14% fade*. Open `preview.html` to see the logo close up, at small sizes and on different backgrounds.

To undo a change, put the old value back and rebuild again.

## Try a value before you choose it

`preview.html` has controls for the dumpling colour, its shading (colour and strength), the cheek blush (colour and strength), the coriander green and the chili red. They change the logo on that page straight away, but they don't change any files. When you like a value, write it into `palette.py` and rebuild.

## Everything you can change this way

| In `scripts/palette.py` | What it changes | How to write it |
|---|---|---|
| `CHILI` | The red of the main logo: the chili oil, the lines and the title | A colour code in quotes, like `'#D0290F'` |
| `DOUGH` | The dumpling's own colour (its body and arms). `'#FFFFFF'` makes it clean white | `'#FEFAF4'` |
| `SHADE` | The colour of the soft shading in its folds and undersides | `'#D88A3E'` |
| `SHADE_OPACITY` | How strong that shading is where it is deepest. `0` removes it | A number like `.4` |
| `TOWEL` | The colour of the towel on its head | `'#FFFFFF'` |
| `HERB` | The coriander green. Its veins and light edges change with it | `'#7EAB16'` |
| `BLUSH` | The cheek colour. `None` means the same as the red | `None`, or a colour code like `'#E8476A'` |
| `BLUSH_OPACITY` | How strong the cheeks are in the centre | A number like `.14` |
| `INK` | The colour of the black logo | `'#141414'` |
| `CREAM` | The colour of the white logo | `'#F7F3EB'` |

The black and white logos use one colour each, so the dumpling colour, its shading, the blush and the green only change the main logo. Where the shading lies, and how far each wash fades, is set in `scripts/shading.py`. For a new colour, the print PDFs work out the printing inks (CMYK) on their own.

Don't edit the files in `dist/`, `Vernon_Logo_Pack/` or `preview.html` directly: the next rebuild replaces them.

## Put the new version on GitHub (optional)

In the same terminal, run these one after the other:

```powershell
git add -u
```

```powershell
git commit -m "Change the cheek blush to 14%"
```

```powershell
git push
```

`git add -u` only takes files that are already on GitHub, so your reference pictures can't be uploaded by accident.

## On another computer

This computer is ready: the tools are in the `.venv` folder inside the project. On a new computer, first install Python 3.12 (python.org) and Node.js (nodejs.org). The cover PDF is made with Microsoft Edge, which Windows already has. Then open a terminal in the project folder and run these two commands once:

```powershell
py -3.12 -m venv .venv
```

```powershell
.\.venv\Scripts\python -m pip install -r requirements.txt
```

## If something goes wrong

- **`No module named …`, or `.venv\Scripts\python` is not recognized:** the tools aren't installed in this folder yet. Run the two commands under *On another computer*.
- **`'npx' is not recognized`:** Node.js is missing. Install it, then open a new terminal.
- **A notice about a new pip release:** you can ignore it.
- **Git lists the cover PDF as changed after every rebuild:** that's normal. Each rebuild gives it a new date stamp, even when nothing on it changed.
