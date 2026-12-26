package br.clivre.mobile;

import android.content.SharedPreferences;
import android.security.keystore.KeyGenParameterSpec;
import android.security.keystore.KeyProperties;
import android.util.Base64;
import java.security.KeyStore;
import java.nio.charset.StandardCharsets;
import javax.crypto.Cipher;
import javax.crypto.KeyGenerator;
import javax.crypto.spec.GCMParameterSpec;

final class Vault {
    static String resolve(SharedPreferences prefs, String provider, String input) throws Exception {
        if (provider.equals("demo") || provider.equals("ollama")) return "";
        String alias = "cl.key." + provider;
        KeyStore store = KeyStore.getInstance("AndroidKeyStore");
        store.load(null);
        Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
        if (input != null && !input.isEmpty()) {
            if (!store.containsAlias(alias)) {
                KeyGenerator gen = KeyGenerator.getInstance("AES", "AndroidKeyStore");
                gen.init(new KeyGenParameterSpec.Builder(alias, KeyProperties.PURPOSE_ENCRYPT | KeyProperties.PURPOSE_DECRYPT)
                    .setBlockModes(KeyProperties.BLOCK_MODE_GCM).setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE).build());
                gen.generateKey();
            }
            cipher.init(Cipher.ENCRYPT_MODE, store.getKey(alias, null));
            byte[] data = cipher.doFinal(input.getBytes(StandardCharsets.UTF_8));
            String value = Base64.encodeToString(cipher.getIV(), Base64.NO_WRAP) + "." + Base64.encodeToString(data, Base64.NO_WRAP);
            if (!prefs.edit().putString(alias, value).commit()) throw new java.io.IOException();
            return input;
        }
        String[] value = prefs.getString(alias, "").split("[.]");
        cipher.init(Cipher.DECRYPT_MODE, store.getKey(alias, null), new GCMParameterSpec(128, Base64.decode(value[0], Base64.NO_WRAP)));
        return new String(cipher.doFinal(Base64.decode(value[1], Base64.NO_WRAP)), StandardCharsets.UTF_8);
    }
}
