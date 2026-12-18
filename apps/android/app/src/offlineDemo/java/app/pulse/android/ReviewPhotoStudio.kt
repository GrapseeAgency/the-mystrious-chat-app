package app.pulse.android

import android.graphics.*
import java.io.ByteArrayOutputStream
import kotlin.random.Random
import kotlin.math.sin

/** Four deterministic, original illustrations rasterized only in the isolated
 * QA account. The recipient receives normal JPEG bytes through the ordinary
 * media pipeline, not a composable image and not an embedded external asset. */
internal object ReviewPhotoStudio {
    val identityKeys = listOf("avatar-crop", "avatar-wave", "avatar-cloud", "avatar-bob", "avatar-bun")
    private val cache = mutableMapOf<String, ByteArray>()
    @Synchronized fun photo(key:String):ByteArray=cache.getOrPut(key) { render(key) }
    private fun render(key:String):ByteArray {
        val ix = (listOf("valley","portrait","street","dunes")+identityKeys).indexOf(key)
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
            3 -> { // Layered cinnamon dunes and long tracks at blue hour.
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
            else -> { // Five distinct fictional head portraits, legible inside a real 44dp avatar.
                val v=ix-4
                val bg=listOf("E9BA87","8DB2B5","DC9C88","8E9FC2","AEC2A1")[v]
                val sky=listOf("87756C","526E79","8A6166","5C6681","6A7761")[v]
                val skin=listOf("BC7958","DAA477","94654F","D49475","AF775A")[v]
                val hair=listOf("39312F","533B35","332D34","4E3540","302B2E")[v]
                val shirt=listOf("42645E","435865","D3AB73","A26C6E","6D6382")[v]
                gradient(bg,sky)
                ellipse(bg,255,105,145,145)
                if(v==3) ellipse(hair,181,210,104,141)
                if(v==4) ellipse(hair,196,104,59,63)
                ellipse(shirt,180,468,175,158);shape(skin,154,263,207,263,222,326,181,355,140,324)
                ellipse(skin,94,237,13,19);ellipse(skin,266,237,13,19)
                ellipse(skin,180,223,84,111)
                when(v){
                    0 -> shape(hair,93,233,86,180,111,132,153,109,212,108,256,134,272,192,218,173,159,171,125,196)
                    1 -> {shape(hair,91,222,83,171,119,126,175,104,225,112,268,158,257,184,231,161,210,151,159,182,116,177)
                        ellipse(hair,127,154,40,27)}
                    2 -> {for((x,y) in listOf(108 to 170,124 to 138,159 to 120,194 to 117,226 to 131,244 to 156,249 to 178))
                            ellipse(hair,x,y,27,26)}
                    3 -> shape(hair,83,245,81,166,112,113,166,92,221,99,263,143,278,246,249,231,238,168,203,148,130,182,108,250)
                    else -> shape(hair,91,228,88,171,116,128,168,110,220,116,260,156,270,215,246,187,214,154,166,161,128,178)
                }
                line(hair,133,213,157,209,5f);line(hair,203,209,227,212,5f)
                ellipse("3E3433",147,228,5,4);ellipse("3E3433",214,228,5,4)
                line("81544C",178,237,172,258,2.4f);line("81544C",172,258,184,260,2.4f)
                line("794A47",160,281,178,285,3.5f);line("794A47",178,285,198,278,3.5f)
                if(v==1 || v==4){p.style=Paint.Style.STROKE;p.strokeWidth=4f
                    ellipse(hair,147,230,26,17);ellipse(hair,213,230,26,17);p.style=Paint.Style.FILL;line(hair,173,226,187,226,3f)}
                if(v==2){ellipse("D9B96B",101,261,4,8);ellipse("D9B96B",259,261,4,8)}
                shape(shirt,12,477,70,369,135,328,177,361,227,326,289,365,355,477)
            }
        }
        // Fine deterministic grain avoids perfectly flat thumbnail silhouettes.
        repeat(8400){p.color=if(random.nextBoolean()) Color.argb(13,255,255,255) else Color.argb(12,0,0,0)
            c.drawPoint(random.nextInt(360).toFloat(),random.nextInt(480).toFloat(),p)}
        return ByteArrayOutputStream().use { out -> check(bmp.compress(Bitmap.CompressFormat.JPEG,88,out));bmp.recycle();out.toByteArray() }
    }
}
