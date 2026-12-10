import Foundation

private func privateReportID(_ value:String)->Bool {
    !value.isEmpty && value.utf8.count<=128 && value.utf8.allSatisfy{(65...90).contains($0) || (97...122).contains($0) || (48...57).contains($0) || $0==45 || $0==95}
}
private func privateReportCursor(_ value:String)->Bool {
    value.utf8.count<=160 && value.range(of:#"^rr1\.[0-9]{1,19}\.0\.[0-9]{1,19}\.[0-9a-f]{64}$"#,options:.regularExpression) == (value.startIndex..<value.endIndex)
}
struct UpdateReportReviewPage:Hashable{
    var cursor="",after=""
    var valid:Bool{cursor.isEmpty ? after.isEmpty : privateReportCursor(cursor) && privateReportID(after)}
}
struct UpdateFiledReport:Decodable,Identifiable{
    let postId,status,submittedAt:String;let reviewedAt:String?
    var id:String{postId}
    var valid:Bool{
        guard privateReportID(postId),let sent=updateCaseDate(submittedAt) else{return false}
        switch status{
        case "received":return reviewedAt==nil
        case "reviewed":guard let reviewedAt,let checked=updateCaseDate(reviewedAt) else{return false};return checked>=sent
        default:return false
        }
    }
}
struct UpdateReportHistory:Decodable{
    let viewerId,requestedCursor,requestedAfter:String;let items:[UpdateFiledReport],next:String?
    var older:UpdateReportReviewPage?{
        guard let next,let last=items.last else{return nil}
        return UpdateReportReviewPage(cursor:next,after:last.postId)
    }
    func checked(_ owner:String,_ r:UpdateReportReviewPage)throws->Self{
        guard !owner.isEmpty,viewerId==owner,r.valid,requestedCursor==r.cursor,requestedAfter==r.after,
              items.count<=30,Set(items.map(\.postId)).count==items.count,items.allSatisfy({$0.valid && $0.postId != r.after}),
              next.map({items.count==30 && $0 != r.cursor && older?.valid==true}) != false else{
            throw PulseAPIClient.Failure(kind:.validation,message:"Report history could not be confirmed.")
        };return self
    }
}
