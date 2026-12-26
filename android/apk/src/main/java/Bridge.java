package br.clivre.mobile;
import android.app.*;
import android.content.*;
import android.os.IBinder;
import com.chaquo.python.*;
import com.chaquo.python.android.AndroidPlatform;
import java.util.concurrent.*;
public class Bridge extends Service {
    static final ExecutorService worker = Executors.newSingleThreadExecutor();
    static volatile String pendingKey;
    static volatile String status="Ponte desligada";
    static boolean active(){return !status.startsWith("Falha")&&!status.equals("Ponte desligada");}
    public IBinder onBind(Intent i){ return null; }
    public int onStartCommand(Intent i,int flags,int id){
        getSystemService(NotificationManager.class).createNotificationChannel(new NotificationChannel("cl","Conversa Livre",2));
        PendingIntent open=PendingIntent.getActivity(this,0,new Intent(this,Main.class),PendingIntent.FLAG_IMMUTABLE);
        startForeground(1,new Notification.Builder(this,"cl").setSmallIcon(android.R.drawable.stat_notify_chat)
            .setContentTitle("Conversa Livre").setContentText("Toque para ver o código ou parar a ponte").setContentIntent(open).setOngoing(true).build());
        status="Iniciando…";
        final String input=pendingKey; pendingKey=null;
        worker.execute(()->{
            try {
                String key;
                try {key=Vault.resolve(getSharedPreferences("cl",0),i.getStringExtra("provider"),input);}
                catch(Exception failure){status="Falha na chave salva. Apague e cole a chave novamente.";stopSelf(id);return;}
                if(!Python.isStarted()) Python.start(new AndroidPlatform(getApplicationContext()));
                String code=Python.getInstance().getModule("session").callAttr("launch",getFilesDir().getAbsolutePath(),i.getStringExtra("provider"),key,i.getStringExtra("model"),getSharedPreferences("cl",0).getString("pin","")).toString();
                status="Código de conexão  •  "+code;
            } catch(Exception e){ status="Falha ao iniciar. Verifique a configuração e a porta 18766."; stopSelf(id); }
        });
        return START_REDELIVER_INTENT;
    }
    public void onDestroy(){
        if(!status.startsWith("Falha")) status="Parando…";
        worker.execute(()->{
            try { if(Python.isStarted()) Python.getInstance().getModule("session").callAttr("stop"); }
            finally { if(status.equals("Parando…")) status="Ponte desligada"; }
        });
        super.onDestroy();
    }
}