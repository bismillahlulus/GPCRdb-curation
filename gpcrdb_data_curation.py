import pandas as pd 
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

def convert_ki_to_pki(df,
                      parameter_col="Parameter",
                      value_cols=("Min", "Max", "Avg")):
    df = df.copy()

    # Mask Ki
    mask_ki = df[parameter_col].str.upper() == "KI"

    if mask_ki.sum() == 0:
        print("⚠️ Tidak ada baris dengan Parameter = Ki.")
        return df

    # Drop baris Ki dengan nilai <= 0 (log(0) dan log negatif TIDAK valid)
    invalid_mask = mask_ki & (
        (df[list(value_cols)] <= 0).any(axis=1)
    )

    if invalid_mask.any():
        print(f"⚠️ {invalid_mask.sum()} baris Ki dibuang karena nilai ≤ 0.")
        df = df.loc[~invalid_mask].copy()
        mask_ki = df[parameter_col].str.upper() == "Ki"

    # Konversi Ki jadi pKi
    for col in value_cols:
        df.loc[mask_ki, col] = -np.log10(df.loc[mask_ki, col])

    # Update parameter
    df.loc[mask_ki, parameter_col] = "pKi"

    print(f"✅ {mask_ki.sum()} baris Ki berhasil dikonversi menjadi pKi.")

    return df

df=pd.read_excel(r"C:\Users\User\OneDrive\Documents\Skripsian\dataset histamin\h4r terbaru.xlsx")
print(df)

#menginklusikan data Ki dan pKi saja
df_filtered=df[df["Parameter"].str.contains("Ki|pKi")]

#df_filtered = convert_ki_to_pki(df_ki)


#quantile binning
if 0:
    print("Original DataFrame head:")
    print(df_filtered.head())
    print("\nDescriptive statistics for 'Ki':")
    print(df_filtered['Avg'].describe())

    n_quantiles = 4 #Ubah sesuai keinginan kuantil

    # labels=False akan mengembalikan integer untuk setiap bin
    # retbins=True akan mengembalikan tepi bin
    # duplicates='drop' menangani nilai duplikat jika ada
    df_filtered['Ki_quantile_bin'], bins = pd.qcut(df_filtered['Avg'], q=n_quantiles, labels=False, retbins=True, duplicates='drop')

    # Membuat label berdasarkan tepi
    bin_labels = [f'{bins[i]:.2f} - {bins[i+1]:.2f}' for i in range(len(bins)-1)]
    df_filtered['Ki_quantile_bin_labeled'] = pd.qcut(df_filtered['Avg'], q=n_quantiles, labels=bin_labels, duplicates='drop')

    print(f"\nDataFrame head with {n_quantiles}-quantile bins:")
    print(df_filtered[['Parameter', 'Ki_quantile_bin', 'Ki_quantile_bin_labeled']].head())
    print("\nBin edges (tepi kuantil):", bins)

    # Grafik distribusi
    plt.figure(figsize=(10, 6))
    sns.countplot(data=df_filtered, x='Ki_quantile_bin_labeled', palette='viridis', order=bin_labels)
    plt.title(f'Distribusi pKi dalam {n_quantiles}-Kuantil')
    plt.xlabel('Kuantil pKi (Rentang Nilai)')
    plt.ylabel('Jumlah Data')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.show()

    print("\nJumlah data per bin:")
    print(df_filtered['Ki_quantile_bin_labeled'].value_counts().sort_index())


#integer binning
if 1:
    print("Original DataFrame head:")
    print(df_filtered.head())
    print("\nDescriptive statistics for 'Avg':")
    print(df_filtered['Avg'].describe())


    # Membulatkan kolom 'Ki' ke integer terdekat
    df_filtered['Ki_rounded'] = df_filtered['Avg'].round().astype(int)

    print("\nDataFrame head with rounded 'Ki':")
    print(df_filtered[['Avg', 'Ki_rounded']].head())

    frequency_dist = df_filtered['Ki_rounded'].value_counts().sort_index()

    print("\nDistribusi Frekuensi 'Avg' (dibulatkan ke integer):\n", frequency_dist)

    # Grafik distribusi frekuensi
    plt.figure(figsize=(12, 6))
    sns.barplot(x=frequency_dist.index, y=frequency_dist.values, palette='viridis')
    plt.title('Distribusi Frekuensi Kolom Avg (Dibulatkan ke Integer)')
    plt.xlabel('Nilai Ki (Integer)')
    plt.ylabel('Jumlah Data')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    #plt.show()

    plt.savefig(r"C:\Users\User\OneDrive\Documents\Skripsian\dataset histamin\integer_bin.jpg")
df_filtered.to_excel(r"C:\Users\User\OneDrive\Documents\Skripsian\dataset histamin\h4r filtered.xlsx")


