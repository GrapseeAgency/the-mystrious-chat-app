package app.pulse.android

import android.graphics.*
import java.io.ByteArrayOutputStream
import kotlin.random.Random
import kotlin.math.sin

/** Four deterministic, original illustrations rasterized only in the isolated
 * QA account. The recipient receives normal JPEG bytes through the ordinary
 * media pipeline, not a composable image and not an embedded external asset. */
internal object ReviewPhotoStudio {
    private val cache = mutableMapOf<String, ByteArray>()
    @Synchronized fun photo(key:String):ByteArray=cache.getOrPut(key) { render(key) }
    private fun render(key:String):ByteArray {
        val ix = listOf("valley","portrait","street","dunes").indexOf(key)
        require(ix >= 0)
        val bmp=Bitmap.createBitmap(360,480,Bitmap.Config.ARGB_8888)
        val c=Canvas(bmp);val p=Paint(Paint.ANTI_ALIAS_FLAG);val random=Random(8726+ix*735)
        fun col(v:String)=Color.parseColor("#"+v)
        fun gradient(top:String, bottom:String, y1:Float=0f,y2:Float=480f) {
            p.shader=LinearGradient(0f,y1,0f,y2,col(top),col(bottom),Shader.TileMode.CLAMP)
            c.drawRect(0f,y1,360f,y2,p);p.shader=null
        }
        fun shape(color:String,vararg v:Int){
            val path=Path().apply{moveTo(v[0].toFloat(),v[1].toFloat());var j=2
                while(j<v.size){lineTo(v[j].toFloat(),v[j+1].toFloat());j+=2};close()}
            p.color=col(color);c.drawPath(path,p)
        }
        fun ellipse(color:String, x:Int,y:Int,rx:Int,ry:Int){
            p.color=col(color);c.drawOval((x-rx).toFloat(),(y-ry).toFloat(),(x+rx).toFloat(),(y+ry).toFloat(),p)
        }
        fun line(color:String,x:Int,y:Int,x2:Int,y2:Int,w:Float=2f){
            p.color=col(color);p.strokeWidth=w;c.drawLine(x.toFloat(),y.toFloat(),x2.toFloat(),y2.toFloat(),p)
        }
        when(ix){
            0 -> { // Dusk, snow-capped ridges doubling in a glacial pool.
                gradient("95A8B6","FFC58E",0f,300f);ellipse("FFE6B2",244,120,26,26)
                shape("7D8290",-10,215,36,163,68,194,132,133,208,208,267,157,370,219,370,315,-10,315)
                shape("4F5D64",-5,274,101,153,152,214,184,180,251,238,305,200,368,272,368,315,-5,315)
                shape("E9E1D2",76,181,101,153,130,187,114,178,104,184,98,171)
                gradient("687F80","233B44",0f+280,480f)
                for(i in 0..145){val y=random.nextInt(284,468);val x=random.nextInt(360);line(if(i%3==0)"B6A88F" else "719394",x,y,x+random.nextInt(3,41),y,1.2f)}
                repeat(66){val x=random.nextInt(-10,360);val y=random.nextInt(268,292);val h=random.nextInt(7,40)
                    shape("344546",x-h/4,y,x,y-h,x+h/4,y)}
            }
            1 -> { // Original graphic portrait, painted from primitives; no real subject.
                gradient("C9AEA0","596F69");ellipse("C4C1A8",52,86,84,84)
                ellipse("4E3D3E",187,233,93,155);shape("66584B",5,491,29,393,151,312,233,316,325,375,376,490)
                shape("B16F57",144,318,147,263,208,256,224,334,185,359)
                ellipse("DA9B78",182,225,66,88)
                shape("403536",108,230,107,150,156,113,235,129,253,187,214,154,181,171,148,190,132,233)
                ellipse("533C38",157,219,5,3);ellipse("533C38",205,216,5,3)
                line("A66659",177,248,186,249,2f);line("914F50",165,268,185,271,3f);line("914F50",185,271,195,267,2f)
                shape("D5C3A5",26,408,140,324,186,361,147,396,121,491,0,491)
                shape("EEE2C8",220,329,314,385,356,491,202,491,180,363)
                repeat(15){val k=it*6;line("AF9F87",213+k,360+k/4,237+k,470,1f)}
            }
            2 -> { // Rain-bright old town street, deep perspective to its vanishing point.
                gradient("93B5BA","E2C0A4");shape("AFA899",0,480,156,257,205,257,360,480)
                for(i in 0..4){val x=i*33;val y=55+i*34
                    shape(listOf("A65C47","C28359","B6946C","966956","C2A07A")[i],x,y,x+36,y+21,x+36,295-i*7,x,330-i*9)
                    for(j in 0..2){val wy=y+38+j*34;shape("544542",x+5,wy,x+18,wy+3,x+18,wy+18,x+5,wy+15)}
                }
                for(i in 0..4){val x=360-i*32;val y=72+i*30
                    shape(listOf("586D68","859592","B4A68B","82897C","AA9781")[i],x,y,x-32,y+24,x-32,285-i*6,x,322-i*7)
                    line("384D4E",x-8,y+21,x-8,293-i*8,3f)}
                repeat(64){val y=random.nextInt(280,477);val dx=(y-255)/2;val x=180+random.nextInt(-dx,dx+1);line("C9BEA3",x,y,x+random.nextInt(3,17),y)}
            }
            else -> { // Layered cinnamon dunes and long tracks at blue hour.
                gradient("6D91A1","F2CE9E");ellipse("FFE1A6",91,133,38,38)
                for (layer in 0..4){
                    val path=Path();path.moveTo(0f,480f)
                    for(x in 0..360 step 3)path.lineTo(x.toFloat(),(190+layer*43+sin(x/85.0+layer*1.24)*32).toFloat())
                    path.lineTo(360f,480f);path.close()
                    p.color=col(listOf("C79873","BF8962","BF7F56","A96B4B","88513F")[layer]);c.drawPath(path,p)
                }
                repeat(19){val t=it/19f;val x=(215+sin(t*5.0)*27).toInt();val y=(248+t*t*204).toInt()
                    ellipse("835740",x,y,(1+t*3).toInt(),(1+t*4).toInt())}
            }
        }
        // Fine deterministic grain avoids perfectly flat thumbnail silhouettes.
        repeat(8400){p.color=if(random.nextBoolean()) Color.argb(13,255,255,255) else Color.argb(12,0,0,0)
            c.drawPoint(random.nextInt(360).toFloat(),random.nextInt(480).toFloat(),p)}
        return ByteArrayOutputStream().use { out -> check(bmp.compress(Bitmap.CompressFormat.JPEG,88,out));bmp.recycle();out.toByteArray() }
    }
}
