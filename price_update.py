from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import json
import random
import threading
import time
import yfinance as yf

tickers_list = ["NOW","TDG","VEEV","CRM","LSS.PA","DUOL","NFLX","CRCT","PYPL","WKL.AS","DASTY","KNEBV.HE","ALPM.PA","FDS","EBAY","CPRT","WMT","NVDA","PTON","ASML","HSIC","IDXX","ADSK","V","NEM","TECN.SW","IFCN.SW","PHIA.AS"
                ,"EKTA-B.ST","NOVO-B.CO","TEL","PLX","KO","AAPL","GIVN.SW","NOK","ASSA-B.ST","MICC","SBUX","XOM","COST","NKE","TSLA","OERL.SW","CDNS","ADYEN.AS","AMS.MC","MCD","BA","ZAL.DE","SHOP","SGPYY","GAW.L","WK","MSCI","TEMN.SW",
                "PLNT","CSCO","VRSK","DE","DIM.PA","MTX.DE","MC.PA","SSNC","DASH","W","QCOM","BESI.AS","INPOY","DHR","HD","CAT","PG","DEO","UHR.SW","CFR.SW","MGDDY","OR.PA","SY1.DE","2UA.F","RMV.L","RR.L","ITRK.L","COLO-B.CO","BATS.L",
                "SMIN.L","ROR.L","SPX.L","AV.L","SN.L","AI.PA","DG.PA","RI.PA","SW.PA","CPG.L","EXPN.L","FICO","NEDAP.AS","EDEN.PA","ALC","SMNNY","SHW","JNJ","CRWD","ABNB","FTNT","TEAM","TRI","ISRG","PLTR","CMCSA","ORLY","ARM","LR.PA",
                "GEBN.SW","KNIN.SW","HOLN.SW","LONN.SW","SIEGY","WRT1V.HE","KCR.HE","STERV.HE","BVI.PA","RMS.PA","BN.PA","SU.PA","SPOT","HNNMY","INTU","GWRE","MNST","FAST","ERNXY","FUR.AS","AMG.AS","VPK.AS","ISS.CO","DEMANT.CO",
                "MAERSK-B.CO","LTMC.MI","REL.L","HWDN.L","ANET","APH","MANH","IMI1.F","AFG.OL","MCO","FTNT","ECL","EQIX","KLAC","COUR","ISRG","AMT","LOTB.BR","BFIT.AS","CRBN.AS","AMP.MI","G1A.DE","DRW3.F","RHM.DE","UNH","TRIP","GIS",
                "SIKA.SW","FISV","SAUHY","UHR.SW","BNTGY","TMRAY","CAP.PA","POOL","EVO.ST","ATCO-A.ST","SDVKY","HEXA-B.ST","SAAB-B.ST","ESSITY-B.ST","MCK","GDDY","WIX","CL","ADP","FTV","TTEK","WRLD","ITW","MTD","SGO.PA","ERF.PA",
                "STZ","DG","SIRI","CROX","MNDY","CALY","HOG","AMGN","GS","IBM","RIO","GSK","NG","LLOY.L","NWG","KLAC","APP","WDC","BKR","ALNY","TTWO","AVGO","AXON","CTAS","LRCX","ADI","AMD","BKNG","AEP","ADBE","ADP","GILD","HON",
                "CSGP","INSM","VZ","SHW","AXP","AMZN","DIS","CVX","JPM","TRV","MRK","MMM","CON.DE","ADDYY","BEI.DE","EONGY","ALV.DE","RAND.AS","MT","IMCD.AS","AEG","AKZA.AS","INGA.AS","NN.AS","KPN.AS","AD.AS","AALB.AS","ABN.AS","ASRNL.AS",
                "HEIA.AS","LKFT.AS","ULVR.L","URW.PA","BNP.PA","KER.PA","ORA.PA","TEP.PA","VIE.PA","STM","CA.PA","RNO.PA","PUB.PA","GLE.PA","CTAS","CHTR","CTSH","DDOG","GEHC","KHC","WDAY","XEL","MU","MELI","MDLZ","ODFL","PANW","PCAR",
                "MPWR","BAS.DE","TXN","ZS","NXPI","SMMNY","BMW.DE","G24.DE","SAP","DB1.DE","DHLGY","BAYRY","RWE.DE","FME.DE","VNA.DE","FRE.DE","HEN3.DE","PAH3.DE","SIE.DE","AIR.DE","DTE.DE","VOW3.DE","MRK","MUV2.DE","MBG.DE","CARL-B.CO",
                "NKT.CO","VWS.CO","NOVO-B.CO","PNDORA.CO","RBREW.CO","AMBU-B.CO","ORSTED.CO","BVNRY","FLS","GN.CO","ROCK-B.CO","JYSK.CO","GMAB","DSV.CO","DANSKE.CO","TM2.F","TRYG.CO","ZEAL.CO","HO.PA","ACA.PA","BOUYY","SAFRY","CS.PA",
                "STLA","BNP.PA","TTE","AIR.PA","SAN.PA","ENGI.PA","AC.PA","VIA.PA","EL.PA","INTC","MCHP","MRVL","MSFT","STX","ROST","TMUS","PDD","PAYX","CEG","CSX","CCEP","FANG","FER","ROP","REGN","PEP","LIN","KDP","HNR1.DE","QIA.F",
                "HEI","CBK","DTG","SNPS","TXN","VRTX","DXCM","EXC","MAR","META","MSTR","GOOGL","KNIN.SW","LOGI","SREN.SW","SIKA.SW","SOON.SW","SCMN.SW","SMWH.L","AMAT","UBS","NESN.SW","NOVN.SW","ROP.SW","SLHN.SW","ZURN.SW","ABBN.SW",
                "SKF-B.ST","ALFA.ST","EQT","EPI-A.ST","ADDT-B.ST","BOL.ST","ERIC-B.ST","TELIA.ST","SKA-B.ST","TEL2-B.ST","TSCO.L","WEIR.L","RTO","CRDA.L","BRBY.L","HLMA.L","GLEN.L","BNZL.L","PSON.L","SGRO.L","SCA-B.ST","AZN","SAND.ST",
                "VOLCAR-B.ST","BAB.L","BA.L","BP","ANTO.L","SBRY.L","SHEL","KGF.L","HLN","FRES.L","INF.L","JD","HSX.L","MNDI.L","WTB.L","VOD","STAN.L","MKS.L","RKT.L","RACE","DPLM.L","CNA.L","BT-A.L","DCC.L","ENT.L","PSON.L","PSN",
                "ITX.MC","AENA.MC","GRF.MC","IDR.MC","MAP.MC","CLNX.MC","REP.MC","LOG.MC","FDR.MC","SLR.MC","MRO.L","SVT.L","CTEC.L","ABF.L","IAG.L","IMB.L","NXT.L","STAN.L","SDLF.L","SSE.L","UU.L","BBOX.L","STJ.L","AAL.L","ADM.L",
                "AAF.L","BARC.L","BLND.L","CCH.L","BKG.L","LGEN.L","SLB","SNA","VLTO","APD","BBY","GEN","GRMN","GD","IBKR","WM","VMC","WST","SYY","TPR","SJM","SWK","RL","RVTY","RSG","ALLE","ALGN","AFL","AZO","AVY","ANET","APTV","BALL",
                "AKAM","ALB","ACN","BLDR","BG","BF-B","UBER","TJX","TSN","TRMB","TT","TYL","TSCO","TGT","ULTA","SWKS","STE","SW","STLD","LUV","STT","TER","TXT","TMO","UNP","URI","WAT","WAB","GWW","SOLV","PM","PPG","RMD","RTX","DGX",
                "ROL","PWR","PHM","VRSN","VTRS","YUM","ZBH","ZBRA","WYNN","ZTS","XYL","WSM","WMB","TKO","TTD","TDY","TRGP","SMCI","SYK","NDAQ","NUE","NVR","NTAP","SPG.F","NDSN","ZTF.L","ANA.MC","ACX.MC","PUIG.MC","ELE.MC","NTGY.MC",
                "ROVI.MC","NCLH","NOC","NWSA","MOS","MSI","TAP","MOH","OMC","OKE","ORLY","OTIS","NRG","PH","NSC","ON","ORCL","PAYC","PKG","PPL","RCL","SPGI","UPS","UAL","WTW","TEL","TROW","ROK","Q","PNR","NTRS","NEM","LULU","LOW",
                "LMT","MTCH","MDT","MGM","MKC","MAS","MRSH","MLM","LYB","MA","AOS","ABT","MO","A","AMCR","ADM","AME","BR","BSX","WIE.VI","VOE.VI","ADRZY","ATS.VI","LNZ.VI","BG.VI","PAL.VI","DIE.DE","MELE.BR","SOLB.BR","UMI.BR",
                "ACKB.BR","FFARM.AS","LIGHT.AS","MICC","ACOMO.AS","NEDAP.AS","TFF.PA","PL8.F","SIGCY","BUCN.SW","SUN.SW","IP.MI","BZU.MI","NEXPF","PRY.MI","GET.PA","TYRES.HE","LXS.DE","DIA.MI","SESG.PA","FUTR.L","WOSG.L","RUI.PA",
                "HUH1V.HE","KGX.DE","AZE.BR","LISN.SW","YOU.L","EVS.BR","ITP.PA","INRN.SW","NOEJ.DE","KTN.F","FIE.F","FPE3.DE","JUN3.DE","NLM.F","BC8.F","KENDR.AS","VID.MC","LHA.DE","MONC.MI","DUFRY","TUB.BR","GALD.SW","DHER.DE",
                "BMXMF","BARN.SW","SALRY","PNDORA.CO","CPR.MI","HAG.DE","HOT.DE","INDT.ST","HOLM-B.ST","PRX.AS","SECU-B.ST","TREL-B.ST","UCB","ACSAF","ASM.AS","BEAN.SW","MGDDY","EVD.DE","EQNR","EVK.DE","LDO.MI","KGSPY","KBX.F","KBGGY",
                "ORKLY","SGSN.SW","UMG.AS","UPM.HE","VACN.SW","YARIY","SCHP.SW","SRT4.F","RYAAY","TEN.MI","VSURE.ST","WISE.L","WRT1V.HE","TIT.MI","TEF.MC","ERIC-B.ST","SUBCY","RXL.PA","SAGA-B.ST","PINE","RED.MC","NEM","NBIS","NESTE.HE",
                "NHYDY","KYGA.L","KESKOB.HE","JRONY","ENX.PA","FER","AKRBF","AER","AIBG.L","AGS.BR","HSBA.L","HBAN.SW","ENEL.MI","DSFIR.AS","EBO.DE","AYV.PA","BAMI.MI","BMED.MI","BMPS.MI","ALO.PA","ABI.BR","AMUN.PA","BZU.MI","DBK.DE",
                "METSO.HE","NIBE-B.ST","NDA-FI.HE","ORNBV.HE","OMV.VI","PST.MI","PRU","RAA.F","RBI.VI","REC.MI","SAMPO.HE","SDZ.SW","SHB-A.ST","ADP.PA","AGS.BR","ARGX","BTRW.L","BKT.MC","SAN","BBVA.MC","SAB.MC","BEIJ-B.ST","BCVN.SW",
                "BKW.SW","BCP.LS","BIRG.IR","CABK.MC","BPE.MI","BOL.ST","AM","FGR.PA","ELISA.HE","EDP.LS","EMSN.SW","EDV.L","ELI.BR","DNBBY","EDPR.LS","ENI.MI","FBK","EXO.AS","BALD-B.ST","GALP.LS","FORTUM.HE","G","GECFF","XGJ.F",
                "GBLB.BR","GET.PA","IBE.MC","IPSEY","IG.MI","INDU-C.ST","SEB-A.ST","SRG.MI","SGSN.SW","SOF.BR","SWED-A.ST","SDLF.L","TLX.F","SREN.SW","SYENS.BR","UU.L","UNI.MI","UCG.MI","TRN","SPSN.SW","SOBI.ST","LIFCO-B.ST","LUND-B.ST",
                "LAND","LEG.F","MNG.L","ISP.MI","LATO-B.ST","INVE-B.ST","BAER.SW","KBC.BR","LI.PA","CVC.AS","COV.PA","III.L","III.L","LSEG.L","PEGA","CIEN","CVNA","CI","CMG","DECK","DVA","EL","GEV","JBL","SNDK","HOOD","SPG","SYF","PFE",
                "PCG","PFG","PNW","PSX","CB","CHD","SCHW","CINF","CL","CRL","CF","CMS","CFG","CMI","ED","COP","COO","CME","CLX","CCI","CRH","DLR","DLTR","WEC","IT","FE","HRL","HWM","PODD","HUBB","HST","BEN","GPN","ABX","CHRW","CNP","BRO",
                "CARR","BXP","CBRE","ACGL","AIZ","ABBV","LNT","AES","ARE","ALL","ASHM.L","BAX","ATO","BNY","XYZ","BIIB","CBOE","COR","CNC","CDW","CPB","CVS","CTVA","DVN","GLW","CPAY","DRI","DOW","ETN","EW","EPAM","DUK","ETR","EMR","EME",
                "ELV","HAS","GNRC","HAL","GPC","HCA","HIG","GM","FCX","FSLR","BDX","BMY","ADP","TECH","MET","MRNA","LYV","MTB","MS","KEYS","IR","JCI","IFF","IP","IVZ","JKHY","JBHT","J","IQV","KLAC","COF","CPT","DHI","DD","D","DAL","DELL",
                "C","CAH","CCL","BLK","ERIE","EFX","EOG","EQT","FDS","EG","FDX","LEN","KMB","EXPD","EXE","EXPE","FFIV","F","FIS","FOX","AJG","AON","FIX","CAG","EIX","ESS","EVRG","ES","EXR","FRT","IRM","INVH","INCY","KEY","TPL","LII","LW",
                "KR","KMI","LHX","UDR","NEE","NI","PLD","O","RJF","PNC","PSA","PEG","PGR","PRU","BX","BAC","BRK-B","APA","APO","ARES","AMP","AWK","AEE","A","FITB","FRT","HLT","HUM","IEX","HSY","HPE","HPQ","LVS","LDOS","KIM","KKR","LLY",
                "MPC","DVN","P","HBAN","HII","ICE","L","OXY","T","COIN","DTE","WFC","WELL","VICI","WRB","VST","DOC","MAA","RF","REG","SBAC","SO","VTR","VLO","UHS","SRE","TFC","GE","CASY","COHR","ECHO","LITE","SLB","GE","VRT","QSR","BN",
                "HHH","SEG","HTZ","ADT","AAP","AAL","KMX","M","VNO","VFC","SIG","BWA","ZION","BFH","FOSL","GAP","AA","CNX","VAL","UNM","URBN","GF8.F","SPCX","NDA-FI.HE","SWDBY","SEBA.F","LIFCO-B.ST","INVE-B.ST","NIBE-B.ST","INDU-C.ST",
                "IBE.MC","UNI.MI","ACS.MC","SCYR.MC","RED.MC","ANE.MC","ENG.MC","COL.MC","ICAGY","MRL.MC","BGEO.L","LMP.L","MNG.L","PSH.L","LAND.L","X4Z.F","PCT.L","SMT.L","EDV.L","IGG.L","FERG","FCIT.L","IHG","III.L","ALW.L","LSEG.L",
                "LIN","ABI.BR","ACKB.BR","SOLB.BR","LOTB.BR","SYENS.BR","UMI.BR","ELI.BR","AED.BR","APAM","MONT.BR","AZE.BR","AGS.BR","WPHB.HM","MELE.BR","ARGX","KESKOB.HE","MANTA.HE","HUH1V.HE","KEMIRA.HE","TYRES.HE","BESI.AS","UMG.AS",
                "OUT1V.HE","VALMT.HE","KCR.HE","TIETO.HE","SSAB-B.ST","QTCOM.HE","GBLB.BR","IBS.LS","ACJ.F","NVG.LS","PHR.LS","COR.LS","CTT.LS","ZEHN.SW","JEN.DE","EGL.LS","SON.LS","NBA.LS","RENE.LS","NOS.LS","FLO.L","NORB-B.ST","MTLS",
                "VAN.BR","FLOB.BR","IBAB.BR","KIN.BR","TESB.BR","SIP.BR","ENRGY.BR","REC.BR","BAR.BR","BPOST.BR","ECONB.BR","IMMO.BR","ONWD.BR","ROU.BR","ONTEX.BR","HARB-B.CO","TCM.CO","HUSCO.CO","BIOPOR.CO","AGF-B.CO","GABR.CO",
                "TGAMES.CO","GREENM.CO","DONKEY.CO","BIF.CO","PFINV.CO","HVID.CO","RBLN-B.CO","RIAS-B.CO","IMPERO.CO","KONSOL.CO","DATA.CO","HOVE.CO","GJ.CO","KLEE-B.CO","STRINV.CO","FED.CO","AGAT.CO","CEMAT.CO","SIG.CO","FFARMS.CO",
                "RTX.CO","GYLD-A.CO","NNIT.CO","CBRAIN.CO","BO.CO","COLUM.CO","FLUG-B.CO","NORTHM.CO","HH.CO","SOLAR-B.CO","TRIFOR.CO","AOJ-B.CO","MTHH.CO","PARKEN.CO","TIV.CO","MATAS.CO"," NXFIL.AS"," AJAX.AS"," AVTX.AS","HYDRA.AS",
                "KENDR.AS","ALFEN.AS","MTRK.AS","AZRN.AS","DKUPL.PA","EXE.PA","ALNSE.PA","BLC.PA","LAT.PA","LOCAL.PA","5UP.F","ATEME.PA","ALHEX.PA","ALESE.PA","GET.DU","MDM.PA","ALMDT.PA","RBO.PA","ALLAN.PA","SFPI.PA","AKW.PA","PARP.PA",
                "ALLIX.PA","ALEXA.PA","ALCIS.PA","ALVU.PA","DEEZR.PA","ALSTW.PA","ALDLT.PA","ALRIB.PA","MLCMB.PA","ALCPB.PA","ALSTI.PA","BON.PA","GPE.PA","FSDV.PA","INF.PA","LIN.PA","PARRO.PA","MBWS.PA","ALBFR.PA","EFG.PA","TFF.PA",
                "ARAMI.PA","LNA.PA","PERR.PA","ALPG.PA","GAM.PA","CVX.PA","ALGIL.PA","KOF.PA","SMCP.PA","LPE.PA","ELIOR.PA","BEN.PA","JCQ.PA","ATO.PA","MALT.PA","SAMS.PA","NRG.PA","FCMC.PA","EQS.PA","QDT.PA","FGA.PA","SCHP.PA","SBT.PA",
                "CEN.PA","LBIRD.PA","ALSEM.PA","ASY.PA","AL2SI.PA","THEP.PA","AUB.PA","SDG.PA","BUR.PA","EXPL.PA","GLO.PA","UBI.PA","WAVE.PA","SAVE.PA","ALVDM.PA","MTU.PA","XFAB.PA","VAC.PA","CDA.PA","NRO.PA","GDS.PA","FNAC.PA","MRN.PA",
                "HAG.DE","ERA.PA","CLARI.PA","TFI.PA","DBG.PA","IPS.PA","VIV.PA","MMT.PA","PLNW.PA","ALHG.PA","EMEIS.PA","RBT.PA","STF.PA","NK.PA","ETL.PA","OPM.PA","FRVIA.PA","ESY.HM","SB1.DE","MSGL.HM","TC1.DE","SYT.DE","TIW.F",
                "SJJ.DE","HAW.DE","MZX.DE","ED4.DE","EVAC.DE","WOLF.DE","MUB.DE","SKB.DE","HMU.DE","FAA.DE","M7U.DE","AEIN.DE","LIK.DE","TTK.DE","TTR1.DE","AAG.DE","VRV.DE","GMM.DE","WEW.DE","BKHT.DE","B5A0.HM","EIS.F","LNSX.F",
                "BYW6.DE","BYW6.DE","ST5.DE","MED.DE","HNR1.DE","SBS.DE","ILM1.DE","ZIL2.DE","A1OS.DE","HOT.DE","ADN1.DE","F3C.DE","UZU.DE","BVB.DE","EKT.DE","A1OS.DE","HFG.DE","BIJ.DE","STM.DE","M12.DE","NOEJ.DE","LPK.DE","WSU.DE",
                "IVU.DE","SIN.DE","HDD.DE","IXX.DE","IFA1.DE","SGL.DE","NB2.DE","MUM.DE","PNE3.DE","EVT.DE","BSL.DE","PSM.DE","TPE.DE","PSAN.DE","PHH2.DE","NLM.DE","GFT.DE","D6H.DE","SSH.F","COK.DE","SHF.DE","MUB.DE","VINC.DE","TIMA.DE",
                "ASTA.VI","1INN.DE","CWC.DE","EUZ.DE","EUK3.DE","DOU.DE","MBB.DE","NA9.DE","NA9.DE","VOS.DE","TMV.DE","JST.DE","SFQ.DE","CHG.DE","GXI.DE","RHK.DE","LXS.DE","INH.DE","DUE.DE","ADV.DE","PFSE.DE","2GB.DE","NCH2.DE","AOF.DE",
                "KTN.DE","KCO.DE","SMHN.DE","HBH.DE","WAC.DE","PFV.DE","ACT.DE","HHFA.DE","YSN.DE","COP.DE","TNIE.DE","KSB3.DE","RDC.DE","HBM.DE","DEZ.DE","SAX.DE","DRW8.DE","CEC.DE","GBF.DE","S92.DE","SZU.DE","JEN.DE","KWS.DE","AFX.DE",
                "FNTN.DE","SDF.DE","ELG.DE","BOSS.DE","WAF.DE","SHA0.DE","FRA.DE","ZAL.DE","FPE3.DE","TKMS.DE","KGX.DE","EVD.DE","G24.DE","UTDI.DE","WCH.DE","IOS.DE","BC8.DE","1U1.DE","AIXA.DE","SPG.DE","AG1.DE","1SXP.DE","R3NK.DE",
                "OHB.DE","AMV0.DE","TUI1.DE","OBCK.DE","PUM.DE","KRN.DE","FIE.DE","SIX2.DE","SZG.DE","APTD.L","BKS.L","HSW.L","LIKE.L","MACF.L","PHAR.L","CGS.L","SHI.L","MOTR.L","SFR.L","TRI.L","XAR.L","FDM.L","IES.L","QTX.L","HPOW.L",
                "ACSO.L","EKF.L","AURR.L","RWA.L","SPEC.L","MPAC.L","VID.L","GTLY.L","DOTD.L","PRE.L","W7L.L","BRCK.L","CRST.L","AOM.L","RCH.L","EYE.L","SAA.L","AXS.L","CAM.L","KGH.L","TUNE.L","MCG.L","ECEL.L","SUP.L","CCP.L","GLE.L",
                "SAV.L","SYNT.L","MUL.L","SML.L","KMR.L","SNWS.L","BTG.L","FNTL.L","SRB.L","SRAD.L","MIDW.L","BOOT.L","VP..L","KP2.L","TSTL.L","ABDP.L","ELCO.L","CER.L","SRT.L","NET.L","FDEV.L","FSJ.L","ZTF.L","TRB.L","CNC.L","LTHM.L",
                "KEYS.L","SAG.L","ASY.L","JDG.L","NCC.L","ADVT.L","DIA.L","ELIX.L","OTB.L","WIL.L","VIC.L","MSI.L","VTU.L","HSP.L","BIG.L","EEE.L","AVG.L","CARD.L","CAML.L","FUTR.L","SWC.L","GMET.L","ALTN.L","CPI.L","NXR.L","KIST.L",
                "OPT.L","NIOX.L","SFOR.L","FRAN.L","AGY.L","TFW.L","FRP.L","WVIA.L","MARS.L","THG.L","DATA.L","PRV.L","BOWL.L","RST.L","MEGP.L","LSC.L","WIX.L","MSLH.L","AT..L","ALFA.L","YNGN.L","YNGA.L","MTL.L","AO.L","JSG.L","RWS.L",
                "JHD.L","GFM.L","TBTG.L","PINE.L","BMY.L","ATG.L","AVON.L","FTC.L","CHRT.L","ASC.L","SMWH.L","TUNG.L","HFD.L","PPH.L","BAG.L","AMS.L","IQE.L","EVPL.L","HFG.L","ITM.L","GFRD.L","PAGE.L","APN.L","COST.L","TRN.L","DOCS.L",
                "CVSG.L","VTY.L","AEP.L","RNWH.L","MGAM.L","GEN.L","PRN.L","DOM.L","VCT.L","DSCV.L","MOON.L","TRST.L","CWR.L","JDW.L","SPI.L","GAMA.L","FGP.L","PETS.L","FEVR.L","MONY.L","JUP.L","BREE.L","MPE.L","ZIG.L","BYIT.L","ELM.L",
                "GDWN.L","HAS.L","QQ.L","TATE.L","SRP.L","BWY.L","KLR.L","HTWS.L","ONT.L","CAN.L","OCDO.L","MGNS.L","GRG.L","GNC.L","GFTU.L","MAB.L","PFD.L","OXIG.L","ATYM.L","WOSG.L","DNLM.L","CURY.L","COA.L","BOY.L","CKN.L","CHG.L",
                "RHIM.L","SRC.L","CRN.L","SSPG.L","KNOS.L","RPI.L","KIE.L","FAN.L","TPK.L","FOUR.L","SNR.L","VLX.L","VSVS.L","REG1V.HE","ENENTO.HE","LINDEX.HE","KREATE.HE","VIK1V.HE","AUROORA.HE","REMEDY.HE","ANORA.HE","FSECURE.HE",
                "LASTIK.HE","ICP1V.HE","RELAIS.HE","PIHLIS.HE","ASPO.HE","CANATU.HE","KOSKI.HE","ETTE.HE","GOFORE.HE","REAKTOR.HE","SRV1V.HE","VERK.HE","SAVOX.HE","NOHO.HE","ORIOLA.HE","SFOODS.HE","HKFOODS.HE","TEM1V.HE","KSL.HE",
                "DIGIA.HE","ADMCM.HE","EXEL.HE","SSH1V.HE","SUY1V.HE","DETEC.HE","IQMX.HE","KALMAR.HE","VAIAS.HE","TYRES.HE","TIETO.HE","SANOMA.HE","PUUILO.HE","BITTI.HE","GRK.HE","ALMA.HE","YIT.HE","FSKRS.HE","TTALO.HE","FIA1S.HE",
                "SCANFL.HE","QTCOM.HE","HARVIA.HE","OLVAS.HE","PON1V.HE","KEMPOWR.HE","FRAMERY.HE","MUSTI.HE","ATRAV.HE","TOKMAN.HE","MEKKO.HE","PAMPALO.HE","RAIVV.HE","CASH.MC","CBAV.MC","TSK.MC","ENC.MC","EBROM.MC","EDR.MC","OHLA.MC",
                "GSJ.MC","MCM.MC","NXT.MC","AMP.MC","ALC.MC","DOM.MC","CLR.MC","TUB.MC","PRS.MC","TLGO.MC","IZER.MC","SOL.MC","AZK.MC","NAT.MC","SEC.MC","PRM.MC","ATRY.MC","SQRL.MC","ATSI.MC","IBG.MC","OLE.MC","NTH.MC","AI.MC","GAM.MC",
                "NEA.MC","VYT.MC","MDF.MC","AMEN.MC","VOC.MC","PUIG.MC","FCC.MC","ACX.MC","FDR.MC","SCYR.MC","CIRSA.MC","CIE.MC","EBRO.MC","DIA.MC","ENO.MC","CAF.MC","CMO.MC","VIS.MC","MEL.MC","ART.MC","DIGIS.MC","HBX.MC","GEST.MC",
                "IMC.MC","HOME.MC","PSG.MC","A3M.MC","VOW.OL","HKY.OL","KLDVK.OL","HDLY.OL","OTOVO.OL","WEST.OL","STECH.OL","SCANA.OL","BOR.OL","KING.OL","GENT.OL","INIFY.OL","STST.OL","ENSU.OL","LOKO.OL","GOD.OL","ITERA.OL","ININ.OL",
                "STRO.OL","IDEX.OL","CONTX.OL","ELABS.OL","HAV.OL","AKOBO.OL","ARR.OL","5PG.OL","WSTEP.OL","CAPSL.OL","CYVIZ.OL","BCS.OL","MVW.OL","EQVA.OL","PROXI.OL","LIFE.OL","CAVEN.OL","NTG.OL","HPUR.OL","NOM.OL","DSRT.OL","OCEAN.OL","2020.OL","TECH.OL","OBSRV.OL",
                "NORBT.OL","SNTIA.OL","SATS.OL","PEXIP.OL","LINK.OL","KCC.OL","ZAP.OL","ENDUR.OL","NAPA.OL","AKVA.OL","BOUV.OL","BEWI.OL","KID.OL","SMOP.OL","MAS.OL","MEDI.OL","HEX.OL","MORLD.OL","MULTI.OL","CAMBI.OL","GENO.OL","NEL.OL","NSKOG.OL","BOHUS.OL","ANDF.OL",
                "PLT.OL","GSF.OL","POL.OL","IWS.OL","NORDH.OL","AGLX.OL","KOA.OL","SALME.OL","NOAP.OL","BMA.OL","MDATA.OL","ISLAX.OL","NRC.OL","DFENS.OL","NKR.OL","NOHAL.OL","NTI.OL","OTEC.OL","APR.OL","TEKNA.OL","PYRUM.OL","KOMPL.OL",
                "GIGA.OL","XPLRA.OL","AFISH.OL","NORCO.OL","LUMI.OL","NORSE.OL","DELIA.OL","OMDA.OL","FLU.VI","DOC.VI","WIE.VI","POS.VI","SMRX.VI","BMAG.VI","AMAG.VI","FQT.VI","LNZ.VI","ETS.VI","AGR.VI","FACC.VI","ROS.VI","SEM.VI",
                "ACAG.AT","MAN.VI","FKA.VI","ZAG.VI","HRX5.VI","PYT.VI","INRN.SW","MED.SW","ARYN.SW","ZEHN.SW","LEHN.SW","AUTN.SW","DOCM.SW","CICN.SW","APGN.SW","MOZN.SW","SWTQ.SW","CNTL.SW","PMN.SW","MEDX.SW","KOMN.SW","MTG.SW","RIEN.SW",
                "ARBN.SW","VBSN.SW","BVZN.SW","ELMN.SW","BYS.SW","BYS.SW","CLTN.SW","OFN.SW","GURN.SW","MIKN.SW","VZUG.SW","MCHN.SW","ASCN.SW","STGN.SW","TIBN.SW","FTON.SW","GAV.SW","LMN.SW","CALN.SW","FHZN.SW","BANB.SW","SUN.SW",
                "SFSN.SW","GF.SW","YPSN.SW","EMMN.SW","DKSH.SW","ADEN.SW","GALE.SW","CLN.SW","HUBN.SW","SFZN.SW","SRAIL.SW","COTN.SW","SUNN.SW","SMG.SW","DOKA.SW","ALSN.SW","MOVE.SW","DAE.SW","AMS.SW","BOSN.SW","SWON.SW","KARN.SW",
                "TXGN.SW","BCHN.SW","SKAN.SW","BELL.SW","AERO.SW","PPGN.SW","LAND.SW","FORN.SW","SENS.SW","JFN.SW","AEVS.SW","BRKN.SW","IMPN.SW","TFIN.MI","DOV.MI","TES.MI","FPE.MI","CAI.MI","BAN.MI","SYS.MI","ORS.MI","KME.MI","CY4.MI",
                "ADV.MI","BF.MI","SGF.MI","PWS.MI","FNM.MI","ABP.MI","EXAI.MI","FF.MI","IMS.MI","DIB.MI","GE.MI","SOM.MI","EGLA.MI","SAB.MI","IWB.MI","ALMS.MI","DHH.MI","ITD.MI","MASI.MI","RFG.MI","RDF.MI","LDB.MI","RES.MI","BSS.MI",
                "B.MI","EM.MI","DEX.MI","SERI.MI","PQ.MI","BEC.MI","SSL.MI","HIK.MI","ECNL.MI","VLS.MI","MARE.MI","AGP.MI","INDB.MI","OMER.MI","NOVA.MI","ILP.MI","GEO.MI","MFEB.MI","ARIS.MI","LUVE.MI","OVS.MI","CEM.MI","SES.MI",
                "AVIO.MI","OROX.MI","ELN.MI","SL.MI","COM.MI","ICOS.MI","DNR.MI","SFER.MI","RWAY.MI","CALT.MI","ITM.MI","GVS.MI","ICOP.MI","YACHT.MI","OS.MI","NWL.MI","NXT.MI","WIIT.MI","SFL.MI","JUVE.MI","CIR.MI","PHN.MI","TXT.MI",
                "PIA.MI","IOT.MI","VARV.MI","FILA.MI","FM.MI","MN.MI","IEG.MI","GHC.MI","RCS.MI","GPI.MI","PRT.MI","MARR.MI","ADB.MI","TYA.MI","CED.MI","SCIB.ST","BBROOM.ST","SFTR.ST","PTRK.ST","9D7.F","HEART.ST","KLIMAT.ST","OPSYH.ST",
                "VIMAB.ST","BUY.ST","BRAVE.ST","AXIC-A.ST","SERT.ST","ORTI-B.ST","LEVEL.ST","EF8.F","PREC.ST","ACROUD.ST","GREAT.ST","IZAFE-B.ST","SODER.ST","NOTEK.ST","X72.F","NEPA.ST","MMGR-B.ST","TELLUS.ST","DIST.ST","ICO.ST","O33.F",
                "POLYG.ST","GCOR.ST","NOSA.ST","SES.ST","DLAB.ST","TSEC.ST","ALBERT.ST","NNH.ST","BIOEX.ST","WPAY.ST","ARCOMA.ST","WISE.ST","HIGHCO-B.ST","MEAB-B.ST","BINERO.ST","SBOK-B.ST","OGUN-B.ST","UTG.ST","CLIME-B.ST","ACUVI.ST",
                "MAGI.ST","CLS-B.ST","META.ST","BLINC-B.ST","LAMM-B.ST","LYGRD.ST","B3.ST","CDMIL.ST","PRCO-B.ST","AVEN.ST","LITI.ST","CFISH.ST","PRO.ST","AVT-B.ST","STW.ST","INQ.ST","BUSER.ST","SUMMAS.ST","EMB.ST","OXE.ST","STAR-B.ST",
                "MODEL.ST","OPTI.ST","DRIL.ST","FLEXM.ST","SIMRIS-B.ST","FREEM.ST","TAGM-B.ST","FRACTL.ST","WTW-A.ST","BALCO.ST","OSSD.ST","4C.ST","INFREA.ST","GY9.F","TENEO.ST","WAYS.ST","ORT-B.ST","VUXEN.ST","QLINEA.ST","TRAIN-B.ST",
                "AGTIRA-B.ST","PION-B.ST","VETT.ST","IMPC.ST","OBD.F","CANDLE-B.ST","1BD.F","MINEST.ST","TOBII.ST","AGES-B.ST","QAIR.ST","NETEL.ST","INTEG-B.ST","TRANS.ST","NIO.ST","96W.F","FERRO.ST","KEBNI-B.ST","NEXAM.ST","X5T.F",
                "PRFO.ST","ACARIX.ST","SPACEN-B.ST","ATIC.ST","CEDER.ST","CNCJO-B.ST","DONE.ST","SKOLON.ST","SIBEK.ST","DEDI.ST","FREJA.ST","G5EN.ST","BEGR.ST","WPTG-B.ST","CX.ST","BOAT.ST","SGG.ST","OBAB.ST","FLEXQ.ST","ONEF.ST",
                "QBEN.ST","GENI.ST","W5.ST","OPTER.ST","UPSALE.ST","CDON.ST","MNTC.ST","GAPW-B.ST","ENRO.ST","8HG.F","OBSE.ST","GRANGX.ST","BRAIN.ST","SNX.ST","SEZI.ST","SLEEP.ST","BOTX.ST","NYOR.ST","NETI-B.ST","K21.F","SVAGF",
                "SEDANA.ST","NELLY.ST","ACCON.ST","EWRK.ST","PROF-B.ST","CTEK.ST","GREEN.ST","ADVE.ST","RROS.ST","ITECH.ST","AAC.ST","EPIS-B.ST","TERNOR.ST","EMBELL.ST","ARPL.ST","SINT.ST","DURC-B.ST","PIERCE.ST","MIDS.ST","RAIL.ST",
                "ALCA.ST","PREV-B.ST","BIM.ST","EQL.ST","ADTR.ST","NTEK-B.ST","PRIC-B.ST","LUMEN.ST","CAG.ST","CARE.ST","SKMO.ST","ARFA.ST","ROC.F","HAKI-B.ST","UNIBAP.ST","ELON.ST","BACTI-B.ST","GARO.ST","ENVAR.ST","DUST.ST","FOH.F",
                "HUMBLE.ST","STIL.ST","KBC.ST","VSSAB-B.ST","KABE-B.ST","ABSO.ST","VERT-B.ST","NOBI.ST","SEYE.ST","GOMX.ST","NANEXA.ST","VOLO.ST","CARA.ST","MSAB-B.ST","SVIK.ST","WSG.ST","CTT.ST","BYGGP.ST","CYNCA.ST","INISS-B.ST",
                "CLAV.ST","KJELL.ST","SOSI1.HE","FG.ST","PAX.ST","LYKO-A.ST","BERNER-B.ST","BICO.ST","CHEF.ST","EXS.ST","BULTEN.ST","RUG.ST","BORG.ST","FNM.ST","QI5.F","AXVIK.ST","CCC.ST","GENO.ST","EG7.ST","7H6.F","ENEA.ST","EOLU-B.ST",
                "BOKUS.ST","SOF-B.ST","PCELL.ST","CRAD-B.ST","SALT-B.ST","FIRE.ST","ECOR.L","PZC.L","DEBS.L","NICL.L","MHA.L","CRW.L","STEM.L","CCR.L","RNK.L","AML.L","DFS.L","GBG.L","LUCE.L","MER.L","FXPO.L","NFG.L","IBST.L","GYM.L",
                "TTG.L","FSTA.L","ESNT.L","MCB.L","FORT.L","HTO.AT","GEKTERNA.AT","AIA.AT","BELA.AT","AKTR.AT","BYLOT.AT","ELHA.AT","PPA.AT","KARE.AT","KRI.AT","AEGN.AT","LAMPS.AT","QUEST.AT","SAR.AT","OTOEL.AT","AVAX.AT","ELLAKTOR.AT",
                "QLCO.AT","PLAKR.AT","OLTH.AT","AEM.AT","ATTICA.AT","INTEK.AT","REALCONS.AT","PROF.AT","INTRK.AT","PLAT.AT","FOYRK.AT","ALMY.AT","ADPS.AT","FAIS.AT","PERF.AT","MODA.AT","EKTER.AT","IATR.AT","DAIOS.AT","ONYX.AT",
                "DOTSOFT.AT","BAHN-B.ST","RAY-B.ST","ACAST.ST","HEM.ST","KARNEL-B.ST","NYAB.ST","RVRC.ST","ZZ-B.ST","VPLAY-B.ST","NOTE.ST","FMM-B.ST","EPEN.ST","SALIX.ST","COOR.ST","HAYPP.ST","COFFEE-B.ST","TANGEN-B.ST","NMAN.ST",
                "BETCO-DKK.CO","ITAB.ST","CEVI.ST","OVZON.ST","BTS-B.ST","SF.ST","IDUN-B.ST","FOI-B.ST","MEKO.ST","PACT.ST","BHG.ST","DUNI.ST","HUM.F","NTECH.ST","NREST.ST","LIME.ST","ELTEL.ST","REJL-B.ST","BMAX.ST","TEQ.ST","FAG.ST",
                "XANO-B.ST","SVED-B.ST","BONAV-A.ST","SUS.ST","BESQAB.ST","SMCRT.ST","KNOW.ST","LMGAB.ST","MTG-B.ST","CLA-B.ST","NOLA-B.ST","BILI-A.ST","AMBEA.ST","BETS-B.ST","SKIS-B.ST","EPRO-B.ST","ALIG.ST","NEWA-B.ST","AFRY.ST",
                "SIVE.ST","SCST.ST","RUSTA.ST","INSTAL.ST","MILDEF.ST","IVSO.ST","VIT-B.ST","INWI.ST","3CA.F","ENGCON-B.ST","HANZA.ST","MIPS.ST","YUBICO.ST","LIAB.ST","INTRUM.ST","SDIP-B.ST","ACAD.ST","BOOZT.ST","STORY-B.ST","HTRO.ST",
                "APOTEA.ST","TROAX.ST","VSURE.ST","VBG-B.ST","DYVOX.ST","MCAP.ST","VISC.ST","SYNSAM.ST","JM.ST","ARJO-B.ST","KAR.ST","TRUE-B.ST","BERG-B.ST","XVIVO.ST","ANOD-B.ST","DOM.ST","MMGR-B.ST","ALLIGO-B.ST","GETI-B.ST","MYCR.ST",
                "SECT-B.ST","AXFO.ST","AAK.ST","LAGR-B.ST","SWEC-A.ST","VOLCAR-B.ST","MCOV-B.ST","ASMDEE-B.ST","LOOMIS.ST","HPOL-B.ST","BRAV.ST","ALLEI.ST","PEAB-B.ST","CLAS-B.ST","HMS.ST","BUFAB.ST","ASKER.ST","OEM-B.ST","MTRS.ST",
                "HACK.ST","AQ.ST","THULE.ST","ALIF-B.ST","ELUX-A.ST","SILEX.ST","EMBRAC-B.ST","HUSQ-B.ST","GRNG.ST","VIMIAN.ST","SHOT.ST","STOR-B.ST","ATT.ST","BEIA-B.ST","NCC-A.ST","SYSR.ST","NCAB.ST","PDX.ST","HM-B.ST","MC.PA",
                "ITX.MC","AKER.OL","1913.HK","IFX.DE","WAWI.OL","CDI.PA","DHL.DE","KOG.OL","AUTO.OL","ALK-B.CO","VEND.OL","HLUN-B.CO","WWI.OL","AENA.MC","CAMX.ST","HAUTO.OL","NOD.OL","BMW.DE","SGO.PA","RKT.L","VEI.OL","BIOA-B.ST",
                "NVT","PCO.WA","LSG.OL","HLAG.DE","KIT.OL","AFG.OL","TPRO.MI","SNI.OL","PHIA.AS","BILL.ST","SCHO.CO","CADLR.CO","ATEA.OL","8TRA.DE","37C.F","JAZZ","JHX","ICLR","NAS.OL","ELK.OL","TKA.DE","HLE.DE","ABVX.PA","NDA.DE",
                "ACLN.SW","ODET.PA","CBDG.PA","STG.CO","BAMNB.AS","VGNT","LBTYA","CRL.MI","JMAT.L","ATE.PA","BB.PA","ENAV.MI","VCT.PA","HILS.L","INCH.L","ALM.MC","EXA.PA","TRMED.OL","SOLB.BR","HAVAS.AS","GHRS","GSL","OBEL.BR","BINV.ST",
                "NOMD","SANION.ST","CRNO-B.ST","DOLE","CCEC","MNO.L","CLVT","AZT.OL","SYNACT.ST","ORGI.L","SNC.LS","DVYSR.ST","ADSE","DICOT.ST","OXB.L","DBV.PA","OCS","POSTI.HE","ESEA","GNFT.PA","OGN.L","GRRR","BRNL.AS","SOFTX.OL",
                "FAR.TO","ALERS.PA","ISOFOL.ST","ICTSF","KDV-B.ST","ELIC.ST","MIO.IR","QCV.MU","ADCT","XINT.ST","MTK.TO","SUR.DE","V3S.HM","HPHA.DE","WMA.CO","EDL.DE","PAL.VI","LNZ.VI","DEZ.DE","SMHN.DE","NDX1.DE","VBK.DE","COP.HM",
                "UTDI.DE","RRTL.DE","EVD.DE","FRA.DE","TUI1.DE","HBH.DE","ZAL.DE","BYW.DE","STR.VI","PAT.DE","VNA.DE","TEG.DE","GYC.DE","AT1.DE","DWNI.DE","HABA.DE","INS.DE","CAI.VI","IMO1.HM","URW.PA","ICAD.PA","MERY.PA","ALTA.PA",
                "NXI.PA","COFA.PA","SCR.PA","MUV2.DE","SLHN.SW","AGS.BR","AGN.AS","G.MI","SAMPO.HE","ALMB.CO","STB.OL","PROT.OL","PRU.L","LRE.L","BBVA.MC","UNI.MC","BPE.MI","MB.MI","INGA.AS","ABN.AS","BG.VI","VONN.SW","EFGN.SW",
                "SHB-A.ST","EVN.VI","RED.MC","ENG.MC","EDP.LS","TRN.MI","A2A.MI","HER.IM","IRE.MI","ACE.MI","VIE.PA","UNO.DE","DRX.L","PNN.L","BKW.SW","REHN.SW","BBN.SW","VZN.SW","SQN.SW","CMBN.SW","GAM.SW","LEON.SW","CENER.BR",
                "SOL.MI","ELIS.PA","EGTX.ST","ZEG.L","IVG.MI","HIAB.HE","RS1.L","JYSK.CO","RILBA.CO","MING.OL","CBG.L","PAG.L","OSB.L","INVP.L","DB1.DE","FLOW.AS","TCAP.L","PLUS.L","CMCX.L","RF.PA","MF.PA","HAL.AS","INVE-B.ST",
                "INDU-A.ST","KINV-A.ST","LUND-B.ST","EQT.ST","PGHN.SW","III.L","ICG.L","ABDN.L","EMG.L","AJB.L","STJ.L","QLT.L","RAT.L","AZM.MI","ALLFG.AS","WLN.PA","VAR.OL","HBR.L","ENOG.L","TLW.L","TE.PA","SPM.MI","SBMO.AS",
                "VK.PA","GTT.PA","VLTSA.PA","SCATC.OL","VER.VI"]

# Remove duplicates while keeping order
tickers_list = list(dict.fromkeys(t.strip() for t in tickers_list if t.strip()))

FX_PAIRS_TO_EUR = ["USD", "GBP", "DKK", "NOK", "SEK", "CHF"]

# --- Rate-limit settings ---------------------------------------------------
MAX_WORKERS = 3            # few parallel workers
MIN_REQUEST_INTERVAL = 0.6 # min seconds between ANY two Yahoo requests (global)
MAX_RETRIES = 5            # retries per request when rate limited
BACKOFF_BASE = 30          # seconds; doubles each retry (30, 60, 120, ...)
PASS_COOLDOWN = 300        # seconds to wait before re-trying failed tickers
MAX_PASSES = 3             # full passes over tickers that failed


class RateLimitExhausted(Exception):
    pass


_lock = threading.Lock()
_next_slot = 0.0  # earliest time the next request may be sent


def _is_rate_limit(exc):
    name = type(exc).__name__
    msg = str(exc).lower()
    return (
        "ratelimit" in name.lower()
        or "too many requests" in msg
        or "429" in msg
        or "rate limit" in msg
    )


def call_with_retry(fn):
    """Run a yfinance call through a global throttle; back off on rate limits."""
    global _next_slot
    for attempt in range(MAX_RETRIES + 1):
        with _lock:
            now = time.monotonic()
            wait = max(0.0, _next_slot - now)
            _next_slot = max(now, _next_slot) + MIN_REQUEST_INTERVAL + random.uniform(0, 0.3)
        if wait:
            time.sleep(wait)
        try:
            return fn()
        except Exception as e:
            if not _is_rate_limit(e):
                raise
            if attempt == MAX_RETRIES:
                raise RateLimitExhausted(str(e))
            delay = BACKOFF_BASE * (2 ** attempt) + random.uniform(0, 5)
            print(f"Rate limited, pausing all workers for {delay:.0f}s...")
            with _lock:
                _next_slot = max(_next_slot, time.monotonic() + delay)


def get_latest_price(symbol):
    """Fetch only the latest price for a symbol using minimal data."""
    ticker = yf.Ticker(symbol)

    # Primary: 5-day daily history (avoids weekend/holiday empty 1d frames)
    try:
        hist = call_with_retry(lambda: ticker.history(period="5d", auto_adjust=True))
        if hist is not None and not hist.empty and "Close" in hist.columns:
            closes = hist["Close"].dropna()
            if not closes.empty:
                return float(closes.iloc[-1])
    except RateLimitExhausted:
        raise
    except Exception as e:
        print(f"History fallback for {symbol}: {e}")

    # Secondary fallback: fast_info.last_price
    try:
        last_price = call_with_retry(lambda: ticker.fast_info.get("last_price"))
        if last_price is not None and not (isinstance(last_price, float) and str(last_price) == "nan"):
            return float(last_price)
    except RateLimitExhausted:
        raise
    except Exception:
        pass

    return None


def fetch_fx_to_eur(ccy):
    """Return how many EUR equal 1 unit of `ccy` (e.g. USD/EUR)."""
    # Try direct pair first (e.g., USDEUR=X)
    direct = get_latest_price(f"{ccy}EUR=X")
    if direct is not None and direct > 0:
        return round(direct, 6)

    # Standard Yahoo convention is EURXXX=X (units of ccy per 1 EUR) -> invert
    inverse = get_latest_price(f"EUR{ccy}=X")
    if inverse is not None and inverse > 0:
        return round(1.0 / inverse, 6)

    return "N/A"


def get_price_and_52w_range(symbol):
    """Return (latest_price, 52w_low, 52w_high) from a single 1-year history request."""
    ticker = yf.Ticker(symbol)

    try:
        # auto_adjust=False -> raw prices, matching the 52-wk range shown on Yahoo
        hist = call_with_retry(lambda: ticker.history(period="1y", auto_adjust=False))
        if hist is not None and not hist.empty:
            closes = hist["Close"].dropna()
            highs = hist["High"].dropna()
            lows = hist["Low"].dropna()
            if not closes.empty and not highs.empty and not lows.empty:
                return (
                    float(closes.iloc[-1]),
                    float(lows.min()),
                    float(highs.max()),
                )
    except RateLimitExhausted:
        raise
    except Exception as e:
        print(f"1y history failed for {symbol}: {e}")

    # Fallback: latest price + fast_info year range
    price = get_latest_price(symbol)
    low = high = None
    try:
        fi = call_with_retry(lambda: ticker.fast_info)
        low, high = fi.get("year_low"), fi.get("year_high")
    except RateLimitExhausted:
        raise
    except Exception:
        pass
    return price, low, high


def get_market_cap(symbol):
    """Return market cap (in the stock's listing currency) or None."""
    ticker = yf.Ticker(symbol)
    try:
        cap = call_with_retry(lambda: ticker.info.get("marketCap"))
        if cap is not None and cap == cap:  # filters out NaN
            return float(cap)
    except RateLimitExhausted:
        raise
    except Exception as e:
        print(f"Market cap failed for {symbol}: {e}")
    return None


def fetch_ticker_price(ticker_symbol):
    print(f"Processing {ticker_symbol}...")
    price, low, high = get_price_and_52w_range(ticker_symbol)
    market_cap = get_market_cap(ticker_symbol)

    def fmt(v):
        return round(float(v), 4) if v is not None else "N/A"

    return {
        "ticker": ticker_symbol,
        "price": price if price is not None else "N/A",
        "52w_low": fmt(low),
        "52w_high": fmt(high),
        "market_cap": round(market_cap) if market_cap is not None else "N/A",
    }


def run_pass(items, worker_fn):
    results, failed = {}, []
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {executor.submit(worker_fn, item): item for item in items}
        for fut in as_completed(futures):
            item = futures[fut]
            try:
                results[item] = fut.result()
            except Exception as e:
                print(f"Failed {item}: {e}")
                failed.append(item)
    return results, failed


def run_with_retries(items, worker_fn, label="items"):
    all_results = {}
    pending = list(items)
    for n in range(1, MAX_PASSES + 1):
        res, pending = run_pass(pending, worker_fn)
        all_results.update(res)
        if not pending:
            break
        if n < MAX_PASSES:
            print(f"{len(pending)} {label} failed; cooling down {PASS_COOLDOWN}s before retry...")
            time.sleep(PASS_COOLDOWN)

    if pending:
        print(f"WARNING: still failed after {MAX_PASSES} passes ({label}): {pending}")

    return all_results


if __name__ == "__main__":
    # 1. Fetch stock prices
    stock_results = run_with_retries(tickers_list, fetch_ticker_price, label="tickers")
    stocks_data = [stock_results[t] for t in tickers_list if t in stock_results]

    # 2. Fetch FX rates (XXX/EUR)
    fx_results = run_with_retries(
        FX_PAIRS_TO_EUR,
        lambda ccy: {"pair": f"{ccy}/EUR", "rate": fetch_fx_to_eur(ccy)},
        label="FX pairs",
    )
    fx_data = {
        f"{ccy}/EUR": fx_results[ccy]["rate"]
        for ccy in FX_PAIRS_TO_EUR
        if ccy in fx_results
    }

    output_data = {
        "last_updated": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "fx_rates": fx_data,
        "stocks": stocks_data,
    }

    with open("prices.json", "w") as f:
        json.dump(output_data, f, indent=4)

    print("Successfully wrote latest prices and FX rates to prices.json.")
