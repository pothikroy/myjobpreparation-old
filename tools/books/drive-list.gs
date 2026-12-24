/* Lists the videos of ONE Google Drive folder in a new Google Sheet: name, id, size.
   It only reads the folder you name and creates the sheet. It changes, shares and deletes nothing. */
const FOLDER = 'PASTE THE FOLDER LINK HERE';

function listVideos() {
  const m = FOLDER.match(/folders\/([\w-]+)/);
  if (!m) throw new Error('Paste the folder link between the quotes on line 3 first.');
  const out = [['name', 'id', 'size']], files = DriveApp.getFolderById(m[1]).getFiles();
  while (files.hasNext()) {
    const f = files.next();
    if (!/\.mp4$/i.test(f.getName())) continue;
    out.push([f.getName(), f.getId(), f.getSize()]);
  }
  const sheet = SpreadsheetApp.create('video-list');
  sheet.getActiveSheet().getRange(1, 1, out.length, 3).setNumberFormat('@').setValues(out);
  console.log((out.length - 1) + ' videos listed. Open this sheet, then File > Download > CSV: ' + sheet.getUrl());
}
