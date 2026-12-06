package main

import (
 "context"
 "database/sql"
 "math"
 "net/http"
 "strings"
 "unicode"
 "unicode/utf16"
)

// Only the existing native composer shapes are persisted. Location sharing
// is explicit; this endpoint does not acquire location or infer it from a user.
func normalizeNativeObject(kind, content string, payload map[string]any) (map[string]any,string,error){
 text:=func(key string,limit int,required bool)(string,bool){
  value,present:=payload[key]
  if !present{return "",!required}
  v,ok:=value.(string)
  v=strings.TrimSpace(v)
  if !ok || (required&&v=="") || len(utf16.Encode([]rune(v)))>limit || strings.IndexFunc(v,unicode.IsControl)>=0{return "",false}
  return v,true
 }
 allowed:=func(keys ...string)bool{
  for key:=range payload{if !oneOf(key,keys...){return false}}
  return true
 }
 switch kind{
 case "sticker":
  glyph,valid:=text("emoji",12,true)
  pack,validPack:=text("pack",40,false)
  if !valid||!validPack||!allowed("emoji","pack")||(content!=""&&content!=glyph){
   return nil,"",fail(http.StatusBadRequest,"Invalid sticker.")
  }
  return map[string]any{"emoji":glyph,"pack":pack},glyph,nil
 case "location":
  lat,hasLat:=payload["lat"].(float64)
  lng,hasLng:=payload["lng"].(float64)
  label,validLabel:=text("label",80,false)
  if !hasLat||!hasLng||!validLabel||!allowed("lat","lng","label")||
   math.IsNaN(lat)||math.IsInf(lat,0)||math.IsNaN(lng)||math.IsInf(lng,0)||math.Abs(lat)>90||math.Abs(lng)>180{
   return nil,"",fail(http.StatusBadRequest,"Invalid location.")
  }
  if content!=""&&content!=label{return nil,"",fail(http.StatusBadRequest,"Location caption did not match its label.")}
  // Core clients disclose only an approximate pin. Preserve that precision
  // at the persistence boundary even for older clients or forged payloads.
  lat,lng=approximateNativeCoordinate(lat),approximateNativeCoordinate(lng)
  preview:=label
  if preview==""{preview="Location"}
  return map[string]any{"lat":lat,"lng":lng,"label":label},preview,nil
 }
 return nil,"",fail(http.StatusBadRequest,"Unsupported message content.")
}

func approximateNativeCoordinate(v float64) float64 {
 rounded:=math.Round(v*100)/100
 if rounded==0{return 0}
 return rounded
}

func rejectNativeObjectTextEdit(ctx context.Context,tx *sql.Tx,id string)error{
 var structured bool
 if err:=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM messages WHERE id=$1 AND native_kind IN ('poll','sticker','location','game','tournament'))",id).Scan(&structured);err!=nil{return err}
 if structured{return fail(http.StatusBadRequest,"This message type cannot be edited.")}
 return nil
}
