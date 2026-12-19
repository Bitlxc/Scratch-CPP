from tests.scratch_multi88_test import Workspace,ROOT,sha,sync_playwright
from pathlib import Path
import tempfile,json
OUT=ROOT/'out/todo89';OUT.mkdir(parents=True,exist_ok=True)
def main():
 report={'sb3':sha((ROOT/'ScratchVM.sb3').read_bytes()),'passed':False,'cases':[]}
 try:
  with tempfile.TemporaryDirectory(dir=OUT) as d,sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');w=Workspace(browser,Path(d)/'iters',report['cases'])
   try:
    def run(s,out='',code=0,error=None):
     (w.files/'main.cpp').write_text('#include <iostream>\n#include <string>\nusing namespace std;\n'+s,encoding='utf8');w.build('coff main',out,code,error=error)
    run('int main(){string s="Az0,9!";std::locale loc;for(std::string::iterator it=s.begin();it!=s.end();it++){if(std::isalpha(*it,loc))cout<<"a";else if(std::isdigit(*it,loc))cout<<"d";else cout<<".";}return 0;}','aad.d.')
    run('bool letters(std::string s){std::locale loc;for(string::iterator it=s.begin();it!=s.end();it++){if(!std::isalpha(*it,loc))return false;}return true;}int main(){if(!letters(""))return 1;if(!letters("Ax"))return 2;if(letters("A7"))return 3;return 0;}')
    run('int main(){int locale=1;return std::isdigit(65,locale);}',error='E927')
    run('int main(){string s="abc";for(string::iterator x=12;x!=s.end();x++){}return 0;}',error='E925')
    intro='using Rows=std::vector<std::string>; int main(){Rows rows;'
    run(intro+'rows.push_back("x");rows.push_back("y");rows.push_back("x");Rows::iterator p=std::find(rows.begin(),rows.end(),"x");if(p!=rows.begin())return 1;std::advance(p,1);cout<<*p<<endl;p=std::find(p,rows.end(),"x");return p-rows.begin();}','y\n',2)
    run(intro+'Rows::iterator p=std::find(rows.begin(),rows.end(),"none");if(p!=rows.end())return 3;rows.push_back("solo");p=std::find(rows.begin(),rows.end(),"none");if(p!=rows.end())return 4;advance(p,-1);cout<<*p;return 0;}','solo')
    run(intro+'rows.push_back("a");rows.push_back("b");rows.push_back("c");Rows::iterator it=rows.begin();Rows::iterator end=rows.end();for(advance(it,1);it!=end;advance(it,1))cout<<*it;return 0;}','bc')
    run(intro+'Rows::iterator p=1;return 0;}',error='E928')
    run("int main(){string s=\"one two three\";char c=' ';if(s.find(c)!=3)return 1;if(s.find(c,4)!=7)return 2;if(s.find('z')!=string::npos)return 3;return 0;}")
    run(intro+'rows.insert(rows.end(),"one");rows.insert(rows.end(),"three");rows.insert(rows.begin()+1,"two");for(string s:rows)cout<<s<<endl;return rows.size();}','one\ntwo\nthree\n',3)
    run(intro+'rows.push_back("a");rows.push_back("b");rows.push_back("c");rows.push_back("d");rows.erase(rows.begin()+1,rows.begin()+3);for(string s:rows)cout<<s;return rows.size();}','ad',2)
    run(intro+'rows.insert(rows.begin(),"b");rows.insert(rows.begin(),"a");rows.insert(rows.end(),"d");rows.insert(rows.begin()+2,"c");rows.erase(rows.begin()+1);for(string s:rows)cout<<s;return rows.size();}','acd',3)
    run(intro+'for(int i=0;i<8;i++)rows.push_back("item");rows.insert(rows.begin()+1,rows[7]);rows.erase(rows.begin()+1,rows.end()-1);rows.erase(rows.end(),rows.end());cout<<rows[0]<<rows[1];return rows.size();}','itemitem',2)
    run(intro+'rows.push_back("abc");rows.erase(rows.begin(),rows.end());return rows.empty();}','',1)
    run(intro+'rows.insert(3,"bad");return 0;}',error='E932')
    report['passed']=True
   finally:w.close();browser.close()
 finally:(OUT/'iterators.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':main()
