package br.clivre.mobile;
import android.content.*;
import android.database.Cursor;
import android.net.Uri;
import android.provider.DocumentsContract;
import android.provider.DocumentsContract.Document;
import java.io.*;
import java.util.zip.*;
import java.util.*;
class Install {
    static final String AUTH="com.z.mas.portby.just6889.internal.documents";
    final ContentResolver resolver;
    Install(Context ctx){resolver=ctx.getContentResolver();}
    Uri child(Uri parent,String name,boolean folder,boolean create) throws IOException {
        Uri children=DocumentsContract.buildChildDocumentsUriUsingTree(parent,DocumentsContract.getDocumentId(parent));
        try(Cursor c=resolver.query(children,new String[]{Document.COLUMN_DISPLAY_NAME,Document.COLUMN_DOCUMENT_ID,Document.COLUMN_MIME_TYPE},null,null,null)){
            if(c==null)throw new IOException();
            while(c.moveToNext()) if(name.equals(c.getString(0))){
                if(folder!=Document.MIME_TYPE_DIR.equals(c.getString(2)))throw new IOException();
                return DocumentsContract.buildDocumentUriUsingTree(parent,c.getString(1));
            }
        }
        if(!create)return null;
        Uri result=DocumentsContract.createDocument(resolver,parent,folder?Document.MIME_TYPE_DIR:"application/octet-stream",name);
        if(result==null||!DocumentsContract.getDocumentId(result).endsWith("/"+name))throw new IOException();
        return result;
    }
    void put(Uri dir,String name,byte[] bytes)throws IOException{
        Uri file=child(dir,name,false,true);
        try(OutputStream out=resolver.openOutputStream(file,"wt")){out.write(bytes);}
        try(InputStream in=resolver.openInputStream(file)){
            if(!Arrays.equals(bytes,read(in)))throw new IOException();
        }
    }
    byte[] read(InputStream in)throws IOException{
        ByteArrayOutputStream buffer=new ByteArrayOutputStream();byte[] b=new byte[8192];int n;
        while((n=in.read(b))>0){if(buffer.size()+n>2000000)throw new IOException();buffer.write(b,0,n);}return buffer.toByteArray();
    }
    void run(Context ctx,Uri tree,String pin)throws IOException{
        if(!AUTH.equals(tree.getAuthority()))throw new IOException();
        String id=DocumentsContract.getTreeDocumentId(tree);
        Uri base=DocumentsContract.buildDocumentUriUsingTree(tree,id);
        String path="/"+id.substring(id.indexOf(':')+1);
        Uri mods;
        if(path.endsWith("/game/Submods")) mods=base;
        else {
            Uri game=path.endsWith("/game")?base:child(base,"game",true,false);
            if(game==null)throw new IOException();
            mods=child(game,"Submods",true,true);
        }
        Uri dir=child(mods,"ConversaLivre",true,true),ui=child(dir,"ui",true,true);
        byte[] script=null;
        try(ZipInputStream z=new ZipInputStream(ctx.getAssets().open("Submod.zip"))){
            ZipEntry e;while((e=z.getNextEntry())!=null){
                String prefix="game/Submods/ConversaLivre/";
                if(!e.getName().startsWith(prefix))continue;
                String name=e.getName().substring(prefix.length());
                if(name.equals("conversa_livre.rpy"))script=read(z);
                else if(name.equals("texts.json"))put(dir,name,read(z));
                else if(name.startsWith("ui/")&&!name.substring(3).contains("/"))put(ui,name.substring(3),read(z));
            }
        }
        if(script==null)throw new IOException();
        put(dir,"cl_pair.txt",pin.getBytes("US-ASCII"));
        put(dir,"conversa_livre.rpy",script);
    }
}