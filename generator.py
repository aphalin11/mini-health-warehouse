
import numpy as np
import pandas as pd
import string 
from config import Config #removed leading '.' for package relative issue
from datetime import date 

################################################################
# Synthetic Quarterly Alignment - Partial Fields Chosen Including 
# MBI, Date of Birth, Market (Between C0001, C0002, C0003),
# Practice Tin, Aligned Provider NPI,  Report Year, Report Quarter,
# KDS - CMS-Provided Quarterly Disease Status, Eligibility Status
################################################################

# seed 
rng = np.random.default_rng(42)  

# MBI 
# simplified MBIs based on uppercase alphabet (excluding S, L, O, B, I, Z for similarity to other numerics)
# and all numerics, but cannot start with zero - total of 11 characters - 4, 7, 10, and 11th space is numeric only
numerics_list = list("ACDEFGHJKMNPQRTUVWXY") 
alpha_list = list(string.digits)
both_list = numerics_list + alpha_list 
id_strings_pools = [list("123456789"),
                     alpha_list, 
                     both_list, 
                     numerics_list, 
                     alpha_list, 
                     both_list, 
                     numerics_list, 
                     alpha_list, 
                     alpha_list, 
                     numerics_list, 
                     numerics_list] 
mbi = "".join(str([rng.choice(p) for p in id_strings_pools])); print(mbi); 

# BIRTH DATE 
# with 5% rate of disability where patient age can be less than 65 
today = pd.Timestamp(date.today())
start_date = today - pd.DateOffset(years = 100)
end_date_elderly = today - pd.DateOffset(years = 65)
end_date_disabled = today - pd.DateOffset(years = 1)
days_between_eld = (end_date_elderly - start_date).days 
days_between_dis = (end_date_disabled - start_date).days 
random_days_dis = rng.integers(0, days_between_dis, endpoint = True)
random_days_eld = rng.integers(0, days_between_eld, endpoint = True)
dob = (start_date + pd.to_timedelta(np.where(rng.random() < 0.05, random_days_dis, random_days_eld), unit = "D")); print(dob);

# MARKET, PRACTICETINS, PROVIDERS 
# 3 Markets 
# 12 Practices (TINs) - 4 per market
# 30 Providers (NPIs) - randomly subset to the practices, but at least one per practice
market_list = ["C0001", "C0002", "C0003"]
tins = rng.integers(100000000, 1000000000, size = 12) # 9 digits that cannot start with 0 
npis = rng.integers(100000000, 199999999, size = 30); print(npis); # 9 digits that start with 1 

market_tins = pd.DataFrame({
    "ckcc": np.repeat(market_list, 4), 
    "practicetin": tins
})

npi_tins = pd.DataFrame({
    "practicetin": np.concatenate([
        tins, 
        rng.choice(tins, size = len(npis) - len(tins))
    ]), 
    "npi": npis 
})

market_tin_npi = pd.merge(npi_tins, market_tins, how = "left", on = ["practicetin"])[["ckcc", "practicetin", "npi"]]
market_tin_npi = market_tin_npi.sort_values(["ckcc", "practicetin"])
market_tin_npi.value_counts()
alignment = market_tin_npi.sample()
ckcc, tin, npi = market_tin_npi.sample().iloc[0]


# MARKET 
# even odds of being in all three sample markets 
# rand_int = rng.random()
# ckcc_id = np.select(
#     condlist= [
#         (rand_int < 0.33), 
#         ((rand_int >= 0.33) & (rand_int < 0.66)), 
#         (rand_int >= 0.66)
#     ], 
#     choicelist= [
#         "C0001", 
#         "C0002", 
#         "C0003" 
#     ], 
#     default = "C0001"
# )
ckcc_id = rng.choice(["C0001", "C0002", "C0003"]); print(ckcc_id); 


# PRACTICETIN 
# 12 practices, 4 for each market in this synthetic data
# not following prefix rule for simplicity 
tins = rng.integers(100000000, 1000000000, size = 12)
ckccs = ["C0001", "C0002", "C0003"]
ckcc_tin_pairs = {
    ckccs[0] : tins[0], 
    ckccs[0] : tins[1], 
    ckccs[0] : tins[3]
}



# create a new mbi randomly, only incldue if not in list already 
mbi_list = [] 
def new_mbi(): 
    for i in range(10): #Config.n_members
        rand = "".join(str([rng.choice(p) for p in id_strings_pools]))

        if rand not in mbi_list: 
            mbi_list.append(rand)



# call new mbi function to create 
def build_members(cfg:Config, rng:np.random.Generator) -> pd.DataFrame: 
    n = cfg.n_members 
    align_year = "2025"