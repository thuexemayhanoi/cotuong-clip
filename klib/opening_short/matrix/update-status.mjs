/** Update only the checked IDs in the Matrix's existing status column.
 * Usage: node update-status.mjs source.xlsx destination.xlsx CT009 CT010 CT012
 * Requires the preinstalled Codex @oai/artifact-tool module.
 */
import { FileBlob, SpreadsheetFile } from '@oai/artifact-tool';
import path from 'node:path';

const [src, dst, ...ids] = process.argv.slice(2);
if (!src || !dst || path.resolve(src) === path.resolve(dst)
    || !ids.length || new Set(ids).size !== ids.length || ids.some(id=>!/^CT\d{3}$/.test(id))) {
  throw Error('Specify two distinct workbook paths and one or more distinct CT IDs.');
}
const wb = await SpreadsheetFile.importXlsx(await FileBlob.load(src));
const sheet = wb.worksheets.getItem('Matrix');
if (sheet.getRange('K5').values[0][0] !== 'Tiến độ') throw Error('Status column mismatch.');
const all = sheet.getRange('B6:B65').values.flat();
if (new Set(all).size !== 60 || all.some(id=>!/^CT\d{3}$/.test(id)) || ids.some(id=>!all.includes(id))) {
  throw Error('Matrix IDs do not match the expected 60 rows.');
}
const applied = [];
for (const id of ids) {
  const c = sheet.getRange(`K${6 + all.indexOf(id)}`);
  if (['Đã duyệt','Đã đăng'].includes(c.values[0][0])) throw Error(`Refusing to downgrade ${id}`);
  c.values = [['REVIEW XQW1']];
  applied.push(id);
}
sheet.getRange('K6:K65').dataValidation = {rule:{type:'list',values:['Ý tưởng','Đã kiểm cờ','Đang dựng','Đã duyệt','Đã đăng','REVIEW XQW1']}};
wb.recalculate();
if (applied.some(id=>sheet.getRange(`K${6 + all.indexOf(id)}`).values[0][0]!=='REVIEW XQW1')) {
  throw Error('Matrix review status was not retained.');
}
const out=await SpreadsheetFile.exportXlsx(wb);
await out.save(dst);
console.log(`Matrix: REVIEW XQW1 for ${applied.join(', ')}`);
