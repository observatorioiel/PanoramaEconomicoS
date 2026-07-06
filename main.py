# from comex import mComex
from estoque_efetivo import mEstoque
from Ibge import mibge
#from icei import micei
from intencao_investir import mIntencaoInvestir
from perspectiva_emprego_industria import mPerspectivaEmprego
from uci import mUCI
from ibc import mibc


def atualizarBanco():
    # mComex()
    # print("Comex Finalizado!!")
    mEstoque()
    print("Estoque Finalizado!!")
    mibc()
    print("IBC Finalizado!!")
    mibge()
    print("IBGE Finalizado!!")
    #micei()
    #print("ICEI Finalizado!!")
    # migpm()
    #rint("IGPM Finalizado!!")
    mIntencaoInvestir()
    print("Intenção de Investir Finalizado!!")
    mPerspectivaEmprego()
    print("Perspectiva de Emprego Finalizado!!")
    mUCI()
    print("UCI Finalizado!!")
    #micc()
    #print("ICC Finalizado!!")


def main():
    atualizarBanco()


main()