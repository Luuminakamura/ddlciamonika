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
        text("Conversa Livre",30);text("ANDROID   /   0.2.4 BETA 3",13);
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
        button("Alternativa • Salvar ZIP",v->startActivityForResult(new Intent(Intent.ACTION_CREATE_DOCUMENT).setType("application/zip").addCategory(Intent.CATEGORY_OPENABLE).putExtra(Intent.EXTRA_TITLE,"ConversaLivre-024.zip"),9));
        text("2   Escolha a conexão",20);
        Spinner provider=new Spinner(this);provider.setAdapter(new ArrayAdapter<String>(this,android.R.layout.simple_spinner_dropdown_item,new String[]{"Demo offline","Gemini","OpenAI","Grok","AionLabs","Ollama local"}));column.addView(provider);provider.setSelection(prefs.getInt("provider",0));
        EditText key=new EditText(this);key.setHint("Chave de API desta sessão");key.setInputType(129);key.setSaveEnabled(false);key.setImportantForAutofill(View.IMPORTANT_FOR_AUTOFILL_NO);column.addView(key);
        EditText model=new EditText(this);model.setHint("Modelo opcional");model.setSingleLine();column.addView(model);
        provider.setOnItemSelectedListener(new AdapterView.OnItemSelectedListener(){
            public void onNothingSelected(AdapterView<?> a){}
            public void onItemSelected(AdapterView<?> a,View v,int n,long id){
                key.setText("");key.setVisibility(n>0&&n<5?View.VISIBLE:View.GONE);
                model.setVisibility(n==0?View.GONE:View.VISIBLE);
            }
        });
        text("Na nuvem, o provedor recebe mensagens e contexto e pode cobrar pelo uso. A demo usa respostas simuladas.",15);
        button("Iniciar e abrir MASL",v->{
            int n=provider.getSelectedItemPosition();String k=key.getText().toString().trim();
            if(n==0||n==5) k="";else if(!k.matches("[!-~]+")||k.contains("://")){toast("Confira sua chave.");return;}
            if(!Bridge.status.startsWith("Falha")&&!Bridge.status.equals("Ponte desligada")){toast("Pare a ponte antes de trocar a conexão.");return;}
            String p=new String[]{"demo","gemini","openai-compat","grok","aionlabs","ollama"}[n];
            prefs.edit().putInt("provider",n).apply();
            Bridge.pendingKey=k;
            startForegroundService(new Intent(this,Bridge.class).putExtra("provider",p).putExtra("model",model.getText().toString().trim()));key.setText("");
            ui.postDelayed(new Runnable(){int attempts=0;public void run(){
                if(isFinishing()||isDestroyed()||!hasWindowFocus())return;
                if(Bridge.status.startsWith("Código")){
                    Intent launch=getPackageManager().getLaunchIntentForPackage("com.z.mas.portby.just6889");
                    if(launch!=null&&prefs.contains("pin"))startActivity(launch);
                }else if(++attempts<60&&!Bridge.status.startsWith("Falha"))ui.postDelayed(this,250);
            }},250);
        });
        status=text("",20);text("3   Deixe o app aberto em segundo plano. No MAS, abra Talk → Conversar livremente. Na instalação manual, digite o código acima.",16);
        button("Abrir MASL",v->{
            Intent launch=getPackageManager().getLaunchIntentForPackage("com.z.mas.portby.just6889");
            if(launch==null){toast("Instale o MASL 3.0.2 primeiro.");return;}
            startActivity(launch);
        });
        button("Parar ponte",v->stopService(new Intent(this,Bridge.class)));
    }
    protected void onActivityResult(int req,int result,Intent data){
        super.onActivityResult(req,result,data);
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