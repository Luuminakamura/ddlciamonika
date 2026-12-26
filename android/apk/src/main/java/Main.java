package br.clivre.mobile;
import android.app.*;
import android.content.*;
import android.os.*;
import android.view.*;
import android.widget.*;
import java.io.*;
public class Main extends Activity {
    LinearLayout column;
    TextView status;
    Handler ui=new Handler(Looper.getMainLooper());
    Runnable refresh=new Runnable(){public void run(){status.setText(Bridge.status); ui.postDelayed(this,500);}};
    protected void onResume(){super.onResume();refresh.run();}
    protected void onPause(){ui.removeCallbacks(refresh);super.onPause();}
    TextView text(String s,int size){
        TextView t=new TextView(this);t.setText(s);t.setTextSize(size);t.setTextColor(0xff243f36);t.setPadding(0,16,0,16);column.addView(t);return t;
    }
    void button(String s,View.OnClickListener l){Button b=new Button(this);b.setText(s);b.setAllCaps(false);b.setOnClickListener(l);column.addView(b);}
    void toast(String msg){Toast.makeText(this,msg,Toast.LENGTH_LONG).show();}
    public void onCreate(Bundle b){
        super.onCreate(b);getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        ScrollView page=new ScrollView(this);column=new LinearLayout(this);column.setOrientation(LinearLayout.VERTICAL);
        int pad=(int)(20*getResources().getDisplayMetrics().density);column.setPadding(pad,pad,pad,pad);page.addView(column);page.setBackgroundColor(0xfff3faf6);setContentView(page);
        text("Conversa Livre",30);text("ANDROID   /   0.2.6 BETA 2",13);
        text("1   Instale o submod",20);
        text("Com o jogo fechado, selecione a pasta game do MASL e toque em Usar esta pasta. Só precisa fazer isso uma vez.",16);
        SharedPreferences prefs=getSharedPreferences("cl",0);
        boolean ready=prefs.contains("pin");
        if(getPackageManager().getLaunchIntentForPackage("com.z.mas.portby.just6889")==null){
            button("Baixar MASL 3.0.2",v->startActivity(new Intent(Intent.ACTION_VIEW,android.net.Uri.parse("https://github.com/New-Traduction-Club/MonikaAfterStory-Android-port/releases/tag/V3.0.2"))));
        }
        button(ready?"Reinstalar no MASL":"Instalar no MASL",v->{
            Intent pick=new Intent(Intent.ACTION_OPEN_DOCUMENT_TREE);
            pick.putExtra(android.provider.DocumentsContract.EXTRA_INITIAL_URI,android.provider.DocumentsContract.buildDocumentUri(Install.AUTH,"root"));
            try{startActivityForResult(pick,10);}catch(ActivityNotFoundException e){toast("Use a instalação pelo ZIP.");}
        });
        button("Alternativa • Salvar ZIP",v->startActivityForResult(new Intent(Intent.ACTION_CREATE_DOCUMENT).setType("application/zip").addCategory(Intent.CATEGORY_OPENABLE).putExtra(Intent.EXTRA_TITLE,"ConversaLivre-026.zip"),9));
        text("2   Escolha a conexão",20);
        Spinner provider=new Spinner(this);provider.setAdapter(new ArrayAdapter<String>(this,android.R.layout.simple_spinner_dropdown_item,new String[]{"Demo offline","Gemini","OpenAI","Grok","AionLabs","Ollama local"}));column.addView(provider);provider.setSelection(prefs.getInt("provider",0));
        EditText key=new EditText(this);key.setHint("Chave de API");key.setInputType(129);key.setSaveEnabled(false);key.setImportantForAutofill(View.IMPORTANT_FOR_AUTOFILL_NO);column.addView(key);
        EditText model=new EditText(this);model.setHint("Modelo opcional");model.setSingleLine();column.addView(model);
        String[] ids={"demo","gemini","openai-compat","grok","aionlabs","ollama"};
        Button forget=new Button(this);forget.setText("Apagar chave salva deste provedor");forget.setAllCaps(false);column.addView(forget);
        Runnable updateKey=()->{
            String id=ids[provider.getSelectedItemPosition()];
            boolean saved=prefs.contains("cl.key."+id);
            key.setHint(saved?"••••••••  Salva • cole outra para trocar":"Cole a chave de API");
            forget.setVisibility(saved?View.VISIBLE:View.GONE);
        };
        forget.setOnClickListener(v->{
            if(Bridge.active()){toast("Pare a ponte primeiro.");return;}
            prefs.edit().remove("cl.key."+ids[provider.getSelectedItemPosition()]).apply();
            key.setText("");updateKey.run();toast("Chave removida deste aparelho.");
        });
        provider.setOnItemSelectedListener(new AdapterView.OnItemSelectedListener(){
            public void onNothingSelected(AdapterView<?> a){}
            public void onItemSelected(AdapterView<?> a,View v,int n,long id){
                key.setText("");key.setVisibility(n>0&&n<5?View.VISIBLE:View.GONE);
                model.setText(prefs.getString("model."+ids[n],""));
                model.setVisibility(n==0?View.GONE:View.VISIBLE);updateKey.run();
            }
        });
        text("Ao iniciar, a chave fica salva com criptografia neste aparelho. Na nuvem, o provedor recebe mensagens e contexto e pode cobrar. A demo usa respostas simuladas.",15);
        button("Iniciar ponte",v->{
            if(Bridge.active()){toast("Pare a ponte antes de trocar a conexão.");return;}
            int n=provider.getSelectedItemPosition();String k=key.getText().toString().trim();
            String p=ids[n];
            if(n==0||n==5) k="";
            else if(!(k.isEmpty()&&prefs.contains("cl.key."+p))&&(!k.matches("[!-~]{1,4096}")||k.contains("://"))){toast("Confira sua chave.");return;}
            String chosen=model.getText().toString().trim();
            prefs.edit().putInt("provider",n).putString("model."+p,chosen).apply();
            Bridge.pendingKey=k;Bridge.status="Iniciando…";
            try{startForegroundService(new Intent(this,Bridge.class).putExtra("provider",p).putExtra("model",chosen));}
            catch(RuntimeException e){Bridge.pendingKey=null;Bridge.status="Falha ao iniciar a ponte.";return;}
            key.setText("");
            ui.postDelayed(new Runnable(){int attempts=0;public void run(){
                updateKey.run();
                if(isFinishing()||isDestroyed()||!hasWindowFocus())return;
                if(Bridge.status.startsWith("Código")){
                    Intent launch=getPackageManager().getLaunchIntentForPackage("com.z.mas.portby.just6889");
                    if(launch!=null&&prefs.contains("pin"))startActivity(launch);
                }else if(++attempts<60&&!Bridge.status.startsWith("Falha"))ui.postDelayed(this,250);
            }},250);
        });
        status=text("",20);text("3   Deixe o app aberto em segundo plano. No MAS, abra Talk → Conversar livremente. Na instalação manual, digite o código acima.",16);
        text("A ponte fecha sozinha? Em Bateria, escolha Conversa Livre e desative a otimização só para este app. Em Xiaomi, Redmi e POCO procure Sem restrições. Isso pode aumentar o consumo. Ao terminar, toque em Parar ponte.",15);
        button("Abrir ajustes de bateria",v->{
            try {startActivity(new Intent(android.provider.Settings.ACTION_APPLICATION_DETAILS_SETTINGS,android.net.Uri.parse("package:"+getPackageName())));}
            catch(RuntimeException e){toast("Abra Configurações → Apps → Conversa Livre → Bateria.");}
        });
        button("Abrir MASL",v->{
            Intent launch=getPackageManager().getLaunchIntentForPackage("com.z.mas.portby.just6889");
            if(launch==null){toast("Instale o MASL 3.0.2 primeiro.");return;}
            startActivity(launch);
        });
        button("Anexar texto",v->{
            try{startActivityForResult(new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*"),12);}
            catch(ActivityNotFoundException e){toast("Instale um gerenciador de arquivos.");}
        });
        button("Ver atualizações",v->Bridge.worker.execute(()->{
            try{
                if(!com.chaquo.python.Python.isStarted())com.chaquo.python.Python.start(new com.chaquo.python.android.AndroidPlatform(getApplicationContext()));
                String url=com.chaquo.python.Python.getInstance().getModule("server").callAttr("check_update",true,"pt-BR").toString();
                runOnUiThread(()->{
                    if(isFinishing()||isDestroyed())return;
                    if(url.isEmpty()){toast("Nenhuma atualização disponível.");return;}
                    new AlertDialog.Builder(this).setTitle("Atualização disponível").setMessage(url.substring(url.lastIndexOf('/')+1)+"\nApós instalar o APK, toque em Reinstalar no MASL.").setPositiveButton("Baixar",(dialog,which)->browse(url)).setNegativeButton("Agora não",null).show();
                });
            }catch(Exception e){runOnUiThread(()->browse("https://github.com/Luuminakamura/ddlciamonika/releases/latest"));}
        }));
        button("Parar ponte",v->stopService(new Intent(this,Bridge.class)));
    }
    void browse(String url){
        try{startActivity(new Intent(Intent.ACTION_VIEW,android.net.Uri.parse(url)));}
        catch(ActivityNotFoundException e){toast("Abra o GitHub em um navegador.");}
    }
    void preview(android.net.Uri uri){
        try{
            if(!"content".equals(uri.getScheme()))throw new IOException();
            String col=android.provider.OpenableColumns.DISPLAY_NAME;
            try(android.database.Cursor c=getContentResolver().query(uri,new String[]{col},null,null,null);InputStream in=getContentResolver().openInputStream(uri)){
                if(c==null||!c.moveToFirst()||in==null)throw new IOException();
                String name=c.getString(0);
                byte[] bytes=new byte[12289];int used=0,n;
                while(used<bytes.length&&(n=in.read(bytes,used,bytes.length-used))>0)used+=n;
                if(used==bytes.length)throw new IOException();
                String text=java.nio.charset.StandardCharsets.UTF_8.newDecoder().decode(java.nio.ByteBuffer.wrap(bytes,0,used)).toString();
                runOnUiThread(()->{
                    if(isFinishing()||isDestroyed())return;
                    ScrollView area=new ScrollView(this);TextView content=new TextView(this);content.setPadding(32,20,32,20);content.setText(text);area.addView(content);
                    new AlertDialog.Builder(this).setTitle("Confira os dados privados antes de enviar à IA").setView(area).setNegativeButton("Cancelar",null).setPositiveButton("Anexar",(a,b)->Bridge.worker.execute(()->{
                        try{com.chaquo.python.Python.getInstance().getModule("session").callAttr("attach",name,text);runOnUiThread(()->toast("Digite /ler no jogo em até 30 minutos."));}
                        catch(Exception e){runOnUiThread(()->toast("Inicie a ponte e escolha TXT, MD, JSON ou CSV sem chaves."));}
                    })).show();
                });
            }
        }catch(Exception e){runOnUiThread(()->toast("Escolha um texto UTF-8 de até 12 KB."));}
    }
    protected void onActivityResult(int req,int result,Intent data){
        super.onActivityResult(req,result,data);
        if(req==12 && result==RESULT_OK && data!=null){new Thread(()->preview(data.getData())).start();return;}
        if(req==10&&result==RESULT_OK&&data!=null){
            if(Bridge.status.startsWith("Código")||Bridge.status.startsWith("Iniciando")){toast("Pare a ponte antes de instalar.");return;}
            toast("Instalando…");
            Bridge.worker.execute(()->{
                try{
                    SharedPreferences prefs=getSharedPreferences("cl",0);
                    String pin=prefs.getString("pin",String.format(java.util.Locale.US,"%08d",new java.security.SecureRandom().nextInt(100000000)));
                    new Install(this).run(this,data.getData(),pin);
                    if(!prefs.edit().putString("pin",pin).commit())throw new IOException();
                    runOnUiThread(()->{toast("Instalado! Escolha a conexão e toque em Iniciar.");recreate();});
                }catch(Exception e){runOnUiThread(()->toast("Não concluído. Selecione game no MASL ou use o ZIP."));}
            });return;
        }
        if(req!=9||result!=RESULT_OK||data==null)return;
        try(InputStream in=getAssets().open("Submod.zip");OutputStream out=getContentResolver().openOutputStream(data.getData())){
            byte[] buf=new byte[8192];int len;while((len=in.read(buf))>0)out.write(buf,0,len);
        }catch(Exception e){toast("Não foi possível salvar o ZIP.");return;}toast("ZIP salvo.");
    }
}