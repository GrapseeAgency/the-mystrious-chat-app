import Foundation

private func exactTopicValue(_ text:String,_ pattern:String,_ size:Int)->Bool{
    !text.isEmpty && text.utf8.count<=size && text.range(of:pattern,options:.regularExpression) == (text.startIndex..<text.endIndex)
}
private func trendSlug(_ s:String)->Bool{exactTopicValue(s,#"^[a-z0-9-]{1,48}$"#,48)}
private func trendCursor(_ s:String)->Bool{exactTopicValue(s,#"^rt1\.[0-9]{1,19}\.0\.[0-9]{1,19}\.[0-9a-f]{64}$"#,160)}
private func trendLang(_ s:String)->Bool{exactTopicValue(s,#"^[a-z]{2,3}(-[a-z0-9]{2,8}){0,3}$"#,30)}
struct UpdateTrendRequest:Equatable{
    let requestId:String;var language="",topic="",cursor="",openId=""
    static func acceptsLanguage(_ value:String)->Bool{value.isEmpty || trendLang(value)}
    var valid:Bool{UUID(uuidString:requestId) != nil && requestId.utf8.count==36 &&
        Self.acceptsLanguage(language) && (topic.isEmpty || trendSlug(topic)) &&
        (!topic.isEmpty || (cursor.isEmpty && openId.isEmpty)) && (cursor.isEmpty || trendCursor(cursor)) &&
        (openId.isEmpty || (cursor.isEmpty && exactTopicValue(openId,#"^[A-Za-z0-9_-]+$"#,128)))}
}
struct UpdateRisingTopic:Decodable,Identifiable{let topic,label:String;var id:String{topic}}
struct UpdateTrendPage:Decodable{
    let viewerId,requestId,language,topic,requestedCursor,openId:String
    let topics:[UpdateRisingTopic],items:[UpdateNote],next:String?
    func checked(_ owner:String,_ r:UpdateTrendRequest)throws->Self{
        func invalid()->PulseAPIClient.Failure{.init(kind:.validation,message:"Public topic results could not be confirmed.")}
        guard !owner.isEmpty,viewerId==owner,r.valid,requestId==r.requestId,language==r.language,topic==r.topic,
              requestedCursor==r.cursor,openId==r.openId,topics.count<=15,Set(topics.map(\.topic)).count==topics.count,
              topics.allSatisfy({trendSlug($0.topic) && !$0.label.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty && $0.label.unicodeScalars.count<=160}) else{throw invalid()}
        if topic.isEmpty{guard items.isEmpty,next==nil else{throw invalid()}}
        else{
            guard topics.count==1,topics.first?.topic==topic,items.count<=30,Set(items.map(\.id)).count==items.count,
                items.allSatisfy({p in p.kind=="post" && p.audience=="public" && p.allowedProjection && p.parentId==nil && p.topics?.contains(topic)==true &&
                    (language.isEmpty || p.language.map({trendLang($0) && $0.split(separator:"-").first==language.split(separator:"-").first})==true)}),
                next.map({openId.isEmpty && items.count==30 && $0 != requestedCursor && trendCursor($0)}) != false,
                openId.isEmpty || (items.count==1 && items.first?.id==openId && next==nil) else{throw invalid()}
        };return self
    }
}
