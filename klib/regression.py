from openpyxl import load_workbook
from engine import load,step
from mc3 import cues
from . import digest

def baseline():
    book=load_workbook('MASTER_MATRIX.xlsx',read_only=True)
    assert len(book.sheetnames)==4
    for game, sheet, size in [('game','pikafish',33),('pilot','AI',152)]:
        _,moves,states=load('data/'+game+'.pgn')
        rows=list(book[sheet].values)[1:]
        assert len(moves)==size and len(states)==len(rows)==size+1
        assert [x[1] for x in rows[1:]]==moves
        assert [x[5] for x in rows]==states
    roots=set()
    for tag,_ in cues():
        if ':' in tag:
            i,branch=tag.split(':')
            roots.add(int(i))
            f=states[int(i)]
            for m in branch.split(','):
                f=step(f,m)
    assert sorted(roots)==[10,27,30,44,48,65,90,148]
    print('AI đấu AI 152/153, danh trận 33/34, 8 điểm rẽ, 4 sheet',digest('MASTER_MATRIX.xlsx'))

if __name__=='__main__':
    baseline()
