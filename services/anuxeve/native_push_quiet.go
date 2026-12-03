package main

import (
 "time"
 _ "time/tzdata"
)

type nativeDeviceQuietHours struct{
 StartMinute int `json:"startMinute"`
 EndMinute int `json:"endMinute"`
 TimeZone string `json:"timeZone"`
}

func(q nativeDeviceQuietHours) location() (*time.Location,bool){
 if len(q.TimeZone)==0||len(q.TimeZone)>128||q.TimeZone=="Local"{return nil,false}
 if q.StartMinute<0||q.StartMinute>=1440||q.EndMinute<0||q.EndMinute>=1440{return nil,false}
 loc,err:=time.LoadLocation(q.TimeZone)
 return loc,err==nil
}

func(q nativeDeviceQuietHours) valid()bool{
 _,ok:=q.location()
 return ok
}

func(q nativeDeviceQuietHours) active(at time.Time)bool{
 if q.StartMinute==q.EndMinute{return false}
 loc,ok:=q.location()
 if !ok{return true}
 local:=at.In(loc)
 now:=local.Hour()*60+local.Minute()
 if q.StartMinute<q.EndMinute{return now>=q.StartMinute&&now<q.EndMinute}
 return now>=q.StartMinute||now<q.EndMinute
}
