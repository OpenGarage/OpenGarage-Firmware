"""Run the real AP handlers: unauthorized requests cannot save or complete setup."""
from pathlib import Path
import re, subprocess, tempfile
root=Path(__file__).resolve().parents[1]
s=(root/'OpenGarage/main.cpp').read_text()
def fn(name):
    return re.search(r'(?:static )?(?:bool|void|uint32_t) '+name+r'\(.*?^}',s,re.M|re.S).group()
code=r'''
#include <cassert>
#include "OpenGarage/setup_window.h"
bool setup_expired=false,room=true;bool setup_room(uint32_t){return room;}
#include <string>
#include <map>
#include <cstring>
#include <cstdint>
#include "OpenGarage/defines.h"
#include "OpenGarage/cloud_policy.h"
#include "OpenGarage/device_key_policy.h"
#include "OpenGarage/body_device_key.h"
#define F(x) x
enum {HTML_SUCCESS=1,HTML_UNAUTHORIZED=2,HTML_DATA_MISSING=16,HTML_DATA_OUTOFBOUND=17,HTML_NOT_PERMITTED=48,HTML_UPLOAD_FAILED=63};
struct String:std::string {
 using std::string::string;using std::string::operator=;
 String& operator=(const char*p){assign(p?p:"");return *this;}
 String& operator+=(uint32_t n){append(std::to_string(n));return *this;}
 String& operator+=(const char*p){append(p);return *this;}
 bool reserve(size_t n){std::string::reserve(n);return true;}
 int toInt()const{return atoi(c_str());}
};
struct Option {String sval;unsigned ival=0;};
struct {Option options[NUM_OPTIONS];bool config_locked=false,has_swrx=true;int state=0,calls=0;
 bool saves=true;
 bool options_save(){++calls;if(!saves){options[OPTION_DKEY].sval="opendoor";options[OPTION_KSET].ival=0;}return saves;}
} og;
namespace OTF {
struct Request {std::string body; const char*getBody()const{return body.data();}size_t getBodyLength()const{return body.size();}
 std::map<std::string,std::string> values;
 char* getQueryParameter(const char*k)const {auto it=values.find(k);return it==values.end()?nullptr:const_cast<char*>(it->second.c_str());}
};
struct Response {int result=0;String body;};
}
void otf_send_result(OTF::Response&r,int code,const char*){r.result=code;}
void otf_send_json(OTF::Response&r,const String&j){r.body=j;}
String scanned_ssids="{\"ssids\":[],\"rssis\":[]";
bool ap_scan_running=false;
constexpr int WIFI_SCAN_RUNNING=-1;
uint32_t setup_trial_ms=0,now_ms=0;uint32_t millis(){return now_ms;}
int curr_mode=OG_MOD_AP,completions=0;
bool setup_trial_started=false,setup_reboot_pending=false;
namespace og_audio {enum class Tune {SETUP_SUCCESS};}
void start_tune(og_audio::Tune){++completions;}
String station_mdns_name(){return "OG_AABBCC";}
void append_json_escaped(String& out,const String& text){out.append(text);}
uint8_t station_disconnect_reason=0;
constexpr int WL_CONNECTED=3;
struct {int link=WL_CONNECTED,scans=0;int status(){return link;}uint32_t localIP(){return 123;}int scanNetworks(bool){++scans;return WIFI_SCAN_RUNNING;}} WiFi;
'''+ '\n'.join(fn(n) for n in ['device_key_matches','verify_device_key','complete_ap_setup','setup_station_ip','on_ap_change_config','on_ap_try_connect','on_ap_finish','on_ap_set_key','on_ap_scan'])+r'''
int main(){
 for(const char*key:{"opendoor","old weak key","old-\xc3\xa9"}) {
  og.options[OPTION_DKEY].sval=key;og.options[OPTION_KSET].ival=1;
  for(const char*sent:{static_cast<const char*>(nullptr),"","wrong",key}) {
   OTF::Request req;req.values={{"ssid","replacement"},{"pass","wifi"},{"host","og"},{"secv","2"},{"cld","otc"},{"auth","token"}};
   if(sent)req.values["dkey"]=sent;
   og.options[OPTION_SSID].sval="original";og.options[OPTION_AUTH].sval="original-token";
   og.options[OPTION_MOD].ival=OG_MOD_AP;og.options[OPTION_HTP].ival=8080;setup_trial_started=false;
   og.options[OPTION_SECV].ival=0;og.calls=0;og.state=OG_STATE_INITIAL;completions=0;
   OTF::Response r;on_ap_change_config(req,r);
   bool good=sent&&!strcmp(sent,key);
   if(!good){assert(r.result==HTML_UNAUTHORIZED&&og.calls==0&&og.state==OG_STATE_INITIAL);
    assert(og.options[OPTION_SSID].sval=="original"&&og.options[OPTION_AUTH].sval=="original-token"&&og.options[OPTION_SECV].ival==0);}
   else assert(r.result==HTML_SUCCESS&&og.calls==1&&og.state==OG_STATE_TRY_CONNECT);
   r={};on_ap_try_connect(req,r);
   if(!good)assert(r.result==HTML_UNAUTHORIZED&&completions==0&&r.body.empty());
   else assert(completions==0&&r.body=="{\"ip\":0}");
   req.body=sent?sent:"";r={};on_ap_finish(req,r);
   assert(r.result==(good?HTML_NOT_PERMITTED:HTML_UNAUTHORIZED)&&completions==0);
   if(good){
    setup_trial_started=true;og.state=OG_STATE_CONNECTED;
    WiFi.link=0;station_disconnect_reason=201;r={};on_ap_try_connect(req,r);
    assert(r.body=="{\"ip\":0,\"reason\":201}");
    WiFi.link=WL_CONNECTED;
    for(int i=0;i<3;++i){r={};on_ap_try_connect(req,r);
     assert(r.body=="{\"ip\":123,\"host\":\"OG_AABBCC.local\",\"port\":8080}"&&og.calls==1&&completions==0);}
    WiFi.link=0;r={};on_ap_finish(req,r);assert(r.result==HTML_NOT_PERMITTED&&og.calls==1);WiFi.link=WL_CONNECTED;
    room=false;on_ap_finish(req,r);assert(r.result==HTML_NOT_PERMITTED&&og.calls==1);room=true;
    og.saves=false;on_ap_finish(req,r);assert(r.result==HTML_UPLOAD_FAILED&&og.options[OPTION_MOD].ival==OG_MOD_AP&&completions==0);
    og.saves=true;og.options[OPTION_DKEY].sval=key;og.options[OPTION_KSET].ival=1;
    on_ap_finish(req,r);assert(r.result==HTML_SUCCESS&&completions==1&&setup_reboot_pending&&og.calls==3);
    on_ap_finish(req,r);assert(r.result==HTML_SUCCESS&&completions==1&&og.calls==3);
   }
  }
 }
 og.options[OPTION_MOD].ival=OG_MOD_AP;room=false;og.options[OPTION_KSET].ival=1;og.calls=completions=0;
 OTF::Request late;late.values["dkey"]=og.options[OPTION_DKEY].sval;late.values["ssid"]="late";OTF::Response denied;
 on_ap_change_config(late,denied);assert(denied.result==HTML_NOT_PERMITTED&&og.calls==0);
 on_ap_try_connect(late,denied);assert(denied.result==HTML_NOT_PERMITTED&&completions==0);room=true;
 // First use cannot save WiFi or complete setup until its key is established.
 og.options[OPTION_KSET].ival=0;og.calls=completions=0;
 OTF::Request req;req.values["ssid"]="first-use";OTF::Response r;
 on_ap_change_config(req,r);assert(r.result==HTML_NOT_PERMITTED&&og.calls==0);
 on_ap_try_connect(req,r);assert(r.result==HTML_NOT_PERMITTED&&completions==0);
 for(const std::string &bad:{std::string("short"),std::string(65,'a'),std::string("longkey123\0suffix",17),std::string(" space-edge")}) {
  req.body=bad;on_ap_set_key(req,r);assert(r.result==HTML_DATA_OUTOFBOUND&&og.calls==0);
 }
 req.body="a valid new key";og.saves=false;on_ap_set_key(req,r);
 assert(r.result==HTML_UPLOAD_FAILED&&og.options[OPTION_KSET].ival==0&&og.options[OPTION_DKEY].sval=="opendoor");
 og.saves=true;on_ap_set_key(req,r);assert(r.result==HTML_SUCCESS&&og.options[OPTION_KSET].ival==1);
 on_ap_scan(req,r);assert(r.body=="{\"ssids\":[],\"rssis\":[],\"has_swrx\":1,\"secv\":"+std::to_string(og.options[OPTION_SECV].ival)+",\"scanning\":0,\"key_required\":1}"&&WiFi.scans==0);
 // Refresh starts one background scan and reports it until the loop completes it.
 OTF::Request rescan;rescan.values["rescan"]="1";
 on_ap_scan(rescan,r);assert(WiFi.scans==1&&r.body.find("\"scanning\":1")!=std::string::npos);
 on_ap_scan(rescan,r);assert(WiFi.scans==1);ap_scan_running=false;
 setup_expired=true;on_ap_scan(rescan,r);assert(WiFi.scans==1);setup_expired=false;
 // A scan would disconnect a joining station: refuse it during a pending or recent unconnected trial.
 og.state=OG_STATE_TRY_CONNECT;on_ap_scan(rescan,r);assert(WiFi.scans==1&&r.body.find("\"scan_deferred\":1")!=std::string::npos);
 on_ap_scan(req,r);assert(r.body.find("scan_deferred")==std::string::npos);og.state=0;
 setup_trial_started=true;setup_trial_ms=now_ms=1000;WiFi.link=0;
 now_ms=60999;on_ap_scan(rescan,r);assert(WiFi.scans==1);
 WiFi.link=WL_CONNECTED;on_ap_scan(rescan,r);assert(WiFi.scans==2);ap_scan_running=false;WiFi.link=0;
 now_ms=61000;on_ap_scan(rescan,r);assert(WiFi.scans==3);ap_scan_running=false;
 setup_trial_started=false;WiFi.link=WL_CONNECTED;
 int calls=og.calls;on_ap_set_key(req,r);assert(r.result==HTML_SUCCESS&&og.calls==calls);
 req.body="a different key";on_ap_set_key(req,r);assert(r.result==HTML_UNAUTHORIZED&&og.calls==calls);
 curr_mode=OG_MOD_STA;on_ap_set_key(req,r);assert(r.result==HTML_NOT_PERMITTED&&og.calls==calls);curr_mode=OG_MOD_AP;
 // Hidden/stale Custom fields cannot block WiFi-only setup when cloud is off.
 og.calls=0;OTF::Request wifiOnly;wifiOnly.values["dkey"]=og.options[OPTION_DKEY].sval;
 wifiOnly.values["ssid"]="wifi-only";wifiOnly.values["cld"]="none";
 wifiOnly.values["otcm"]="1";wifiOnly.values["bdmn"]="http://bad hidden value";wifiOnly.values["bprt"]="bad";
 on_ap_change_config(wifiOnly,r);assert(r.result==HTML_SUCCESS&&og.calls==1);
 // Default OTC setup keeps legacy ws.cloud.openthings.io:80 on disk so downgrading to 1.2.6 connects cleanly.
 og.calls=0;OTF::Request defaultOtc;defaultOtc.values["dkey"]=og.options[OPTION_DKEY].sval;
 defaultOtc.values["ssid"]="home-wifi";defaultOtc.values["cld"]="otc";
 defaultOtc.values["auth"]=std::string(32,'a');defaultOtc.values["otcm"]="0";defaultOtc.values["nossl"]="0";
 defaultOtc.values["bdmn"]="ws.openthings.io";defaultOtc.values["bprt"]="443";
 on_ap_change_config(defaultOtc,r);
 assert(r.result==HTML_SUCCESS&&og.calls==1&&og.options[OPTION_OTCM].ival==0&&og.options[OPTION_NOSSL].ival==0);
 assert(og.options[OPTION_BDMN].sval==DEFAULT_OTC_DMN&&og.options[OPTION_BPRT].ival==DEFAULT_OTC_PRT);
 // Custom OTC setup saves the explicit custom endpoint.
 og.calls=0;OTF::Request customOtc=defaultOtc;customOtc.values["otcm"]="1";
 customOtc.values["bdmn"]="custom.example";customOtc.values["bprt"]="8443";
 on_ap_change_config(customOtc,r);
 assert(r.result==HTML_SUCCESS&&og.calls==1&&og.options[OPTION_OTCM].ival==1&&og.options[OPTION_NOSSL].ival==0);
 assert(og.options[OPTION_BDMN].sval=="custom.example"&&og.options[OPTION_BPRT].ival==8443);
 // A corrupt configuration is never first-use authorization.
 og.config_locked=true;og.calls=completions=0;r={};
 on_ap_change_config(req,r);assert(r.result==HTML_NOT_PERMITTED&&og.calls==0);
 on_ap_try_connect(req,r);assert(r.result==HTML_NOT_PERMITTED&&completions==0);
}
'''
with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'test'
    subprocess.run(['g++','-std=c++11','-Wall','-Wextra','-Werror','-Wno-unused-parameter','-I',str(root),'-x','c++','-','-o',str(p)],input=code,text=True,check=True)
    subprocess.run([str(p)],check=True)
assert s.count('complete_ap_setup()')==2  # definition and explicit Finish only
assert 'otf->on("/setup_finish", on_ap_finish, OTF::HTTP_POST)' in s
assert 'otf->on("/setup_key", on_ap_set_key, OTF::HTTP_POST)' in s
print('PASS: first-use key, established AP authorization, read-only address polling, Finish refusal/retry and one restart')
