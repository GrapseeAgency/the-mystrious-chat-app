package main

import "errors"

var nativeGameWinLines=[8][3]int{
 {0,1,2},{3,4,5},{6,7,8},{0,3,6},{1,4,7},{2,5,8},{0,4,8},{2,4,6},
}

type nativeGamePosition struct{
 Board string
 Turn string
 Status string
 Moves int
}

func nativePlaceGamePiece(position nativeGamePosition,side string,cell int)(nativeGamePosition,error){
 if len(position.Board)!=9||position.Status!="active"||
  !oneOf(side,"X","O")||position.Turn!=side||cell<0||cell>=9||position.Board[cell]!=' '{
  return position,errors.New("That move is no longer available.")
 }
 board:=[]byte(position.Board)
 board[cell]=side[0]
 next:=nativeGamePosition{Board:string(board),Turn:"O",Status:"active",Moves:position.Moves+1}
 if side=="O"{next.Turn="X"}
 for _,line:=range nativeGameWinLines{
  if board[line[0]]==side[0]&&board[line[1]]==side[0]&&board[line[2]]==side[0]{
   next.Turn=side
   if side=="X"{next.Status="x_won"}else{next.Status="o_won"}
   return next,nil
  }
 }
 if next.Moves==9{next.Status="draw";next.Turn=side}
 return next,nil
}
